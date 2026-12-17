const fs=require('fs'),assert=require('assert'),{supervise}=require('../app/engine.js');
const data=JSON.parse(fs.readFileSync(__dirname+'/../app/snapshot.js','utf8').split('snapshot=')[1].split(';')[0]);
const w=fs.readFileSync(__dirname+'/../models/weights.csv','utf8').trim().split(/\r?\n/).map(x=>x.split(','));
const all=data.assets.map((_,i)=>i),d='2025-12-31';
let max=0;
for(let date of Object.keys(data.cov)){
 const result=supervise(data,date,all,.6,0);
 result.A.forEach((a,j)=>{
  const target=w.find(x=>x[0]==date&&x[1]==result.stats[j].strategy).slice(2);
  a.forEach((v,k)=>{max=Math.max(Math.abs(target[k]-v),max)});
 });
}
console.log('Maximum difference across all archive weights',max);
assert(max<.0001);
const go=(method=0,l=.60,s='normal',sel=all,date=d)=>supervise(data,date,sel,l,method,s);
assert(!go().issues.length);
assert(go(2).issues.length);
assert(go(0,.02).issues.length);
assert.throws(()=>go(0,.9,'normal',[2]));
assert.throws(()=>go(0,.9,'normal',all,'2026-01-31'));
assert.throws(()=>go(0,-1));
assert(go(2,.9,'normal',[0,1,2,3,4,5,6,7,8,9]).A.length===4);
for(let scenario of ['cap','future','fake'])assert(go(0,.60,scenario).issues.length);
console.log(go().stats, '10 scenarios passed')
