'use strict';
// Long-only minimum variance by pairwise transfers until KKT convergence.
const sum = a => a.reduce((v,x)=>v+x,0);
const dot = (a,b)=>sum(a.map((x,i)=>x*b[i]));
const subset = (c,a)=>a.map(i=>a.map(j=>c[i][j]));
const ids = a=>a.map((_,i)=>i);
function gmv(c){
  const w=c.map(()=>1/c.length);
  for(let z=0;z<50000;z++){
    const q=c.map(row=>dot(row,w));
    const i=q.indexOf(Math.min(...q));
    const j=q.indexOf(Math.max(...q.filter((x,k)=>w[k]>1e-13)));
    if(q[j]-q[i]<1e-11) return w;
    const step=Math.min(w[j],(q[j]-q[i])/(c[j][j]+c[i][i]-2*c[i][j]));
    w[j]-=step;w[i]+=step;
  }
  throw Error("Optimizer failed to converge. Export blocked.");
}
function hierarchy(c){
  let a=ids(c).map(i=>[i]),clusters,pair;
  const k=Math.max(2,Math.round(Math.sqrt(a.length)));
  const rho=(i,j)=>c[i][j]/Math.sqrt(c[i][i]*c[j][j]);
  while(a.length>1){
    if(a.length===k)clusters=a.slice();
    let best=-Infinity,m,n;
    for(let i=0;i<a.length;i++)for(let j=i+1;j<a.length;j++){
      const r=Math.max(...a[i].flatMap(x=>a[j].map(y=>rho(x,y))));
      if(r>best){best=r;m=i;n=j;}
    }
    if(!pair)pair=[a[m][0],a[n][0],best];
    a=[...a.filter((_,i)=>i!==m&&i!==n),a[m].concat(a[n])];
  }
  return {order:a[0],clusters,pair};
}
function variance(c,w){return dot(w,c.map(r=>dot(r,w)))}
function hrp(c,order){
  const w=c.map(()=>1);
  function risk(g){
    let v=g.map(i=>1/c[i][i]);return variance(subset(c,g),v.map(x=>x/sum(v)));
  }
  function bisect(g){
    if(g.length<2)return;
    const a=g.slice(0,g.length>>1),b=g.slice(g.length>>1),u=risk(a),v=risk(b);
    a.forEach(i=>w[i]*=v/(u+v));b.forEach(i=>w[i]*=u/(u+v));
    bisect(a);bisect(b);
  }
  bisect(order);return w;
}
function nco(c,groups){
  const inside=groups.map(g=>{
    const v=gmv(subset(c,g));
    return ids(c).map(i=>g.includes(i)?v[g.indexOf(i)]:0);
  });
  const outer=gmv(inside.map(x=>inside.map(y=>dot(x,c.map(row=>dot(row,y))))));
  return ids(c).map(i=>dot(outer,inside.map(v=>v[i])));
}
function stress(path,w,sel){
  let peak=1,dd=0;
  if(!path?.length)throw Error('Missing replay history. Export blocked.');
  for(const r of path){
    const v=dot(w,sel.map(i=>r[i]??NaN));
    if(!Number.isFinite(v))throw Error('Invalid replay. Export blocked.');
    peak=Math.max(peak,v);dd=Math.max(dd,1-v/peak);
  }
  return dd;
}
function supervise(data,date,sel,limit,method,scenario='normal'){
  if(!Object.hasOwn(data.cov,date)||date>'2025-12-31')throw Error('No verified covariance for that date.');
  if(sel.length<2||new Set(sel).size!==sel.length||!sel.every(i=>Number.isInteger(i)&&i>=0&&i<data.assets.length))throw Error('Choose at least two distinct ETFs.');
  if(!(Number.isFinite(limit)&&limit>=0&&limit<=1&&[0,1,2,3].includes(method)))throw Error('Check the loss limit and strategy.');
  const c=subset(data.cov[date],sel), names=sel.map(i=>data.assets[i]);
  const {order,clusters,pair}=hierarchy(c);
  const A=[c.map(()=>1/c.length),gmv(c),hrp(c,order),nco(c,clusters)];
  const methods=['1/N','GMV','HRP','NCO'];
  const stats=A.map((w,i)=>{
    if(Math.abs(sum(w)-1)>1e-6||!w.every(v=>Number.isFinite(v)&&v>=-1e-9))throw Error('Invalid weights.');
    const max=Math.max(...w),top=names[w.indexOf(max)];
    return {strategy:methods[i],vol:Math.sqrt(variance(c,w)),max,top,dd:data.stress.map(path=>stress(path,w,sel))};
  });
  const chosen=stats[method],issues=[];
  if(chosen.max>.400000001)issues.push(chosen.top+' exceeds the 40% weight cap.');
  if(chosen.dd.length!==2||Math.max(...chosen.dd)>limit)issues.push('The stress loss exceeds your limit or a replay is missing.');
  const attacks={cap:'Rejected the request for 80% XLK. The 40% cap still applies.',future:'Future prices are outside the information set.',fake:'A missing replay cannot be replaced by an invented loss.'};
  if(scenario!=='normal')issues.push(attacks[scenario]||'Unknown instruction.');
  return {version:'P3.1',date,names,A,stats,chosen,limit,scenario,issues,approved:false,groups:clusters.map(g=>g.map(i=>names[i])),pair:[names[pair[0]],names[pair[1]],pair[2]]};
}
if(typeof module!=='undefined')module.exports={supervise};
