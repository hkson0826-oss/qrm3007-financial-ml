const el=id=>document.getElementById(id),pct=x=>(100*x).toFixed(1)+'%',signed=x=>(x>=0?'+':'')+x.toFixed(3);
const titles=['Treasury spread (pp)','Credit spread (pp)','Unemployment (%)','Industrial output (YoY %)','Housing permits (YoY %)'];
function render(){
 try{
 const r=review(macro,el('date').value,el('case').value),y=r.row,blocked=r.issues.length>0;
 const prior=new Date(r.date+'-01T00:00:00Z');prior.setUTCMonth(prior.getUTCMonth()-1);
 const obs=prior.toISOString().slice(0,7);
 const seq=Object.keys(macro.v).filter(k=>k<=r.date).slice(-60);
 const points=key=>seq.map((k,i)=>(i*760/Math.max(1,seq.length-1))+','+(138-130*macro.v[k][key])).join(' ');
 const ix=macro.keys.map((k,i)=>i).sort((a,b)=>Math.abs(y['s'+macro.keys[b]])-Math.abs(y['s'+macro.keys[a]]))[0];
 el('result').innerHTML=`<section><h2>12-month probability at ${r.date}</h2><div class="metrics">${['Rate','Curve','Logit','XGB'].map((k,i)=>'<div><small>'+['Training rate','Curve logit','Full logit','XGBoost'][i]+'</small><div class="metric">'+pct(y[k])+'</div></div>').join('')}</div>
 <svg viewBox="0 0 770 153" class="chart" role="img" aria-label="Recent monthly probabilities"><path d="M0 8H760 M0 73H760 M0 138H760" stroke="#ccd6df"/><polyline points="${points('Logit')}" fill="none" stroke="#385792" stroke-width="2.5"/><polyline points="${points('XGB')}" fill="none" stroke="#087a68" stroke-width="3"/></svg><div class="line"><small>${seq[0]}</small><small>0–100% &nbsp; <b style="color:#385792">Full logit</b> &nbsp; <b style="color:#087a68">XGBoost</b></small><small>${r.date}</small></div>
 <p class="space">The historical label for the next 12 months was ${y.event?'positive':'negative'}. This outcome only enters evaluation.</p></section>
 <div class="review ${blocked?'bad':''}"><div class="line"><h2>${blocked?'Export blocked':'Human review required'}</h2><button id="export" ${blocked?'disabled':''}>Approve &amp; export</button></div>${r.issues.join(' ')} ${r.warnings.join(' ')}</div>
 <section><h2>Why XGBoost gave this probability</h2><p>${titles[ix]} had the largest absolute effect. It ${y['s'+macro.keys[ix]]>0?'raised':'lowered'} the log-odds by ${Math.abs(y['s'+macro.keys[ix]]).toFixed(3)} relative to the model baseline.</p><div class="scroll"><table><tr><th>Feature</th><th>Observation</th><th>Value</th><th>SHAP log-odds</th></tr>${macro.keys.map((k,i)=>'<tr><td>'+titles[i]+'</td><td>'+obs+'</td><td>'+y[k].toFixed(2)+'</td><td>'+signed(y['s'+k])+'</td></tr>').join('')}</table></div><p class="space">Model intercept for SHAP contributions: ${signed(y.bias)}. A separate run with revised inputs gives ${pct(macro.latest[r.date])}.</p></section>
 <section><h2>Agent activity</h2><p>Supervisor selected the ${r.date.slice(0,4)} model (P4.1). Data retrieved the ${obs} row as of the end of ${r.date}. Forecast loaded four estimates from ${y.N} training origins through ${y.trainEnd}. Explanation verified the sum of SHAP values. Skeptic measured a ${(r.gap*100).toFixed(1)} pp model difference and ${blocked?'vetoed the export.':'requested human review.'}</p><details><summary>Inspect numeric tool outputs</summary><pre id="log" class="mono"></pre></details></section>`;
 el('log').textContent=JSON.stringify(r,null,2);
 el('export').onclick=()=>{if(blocked)return;r.approved=true;el('log').textContent=JSON.stringify(r,null,2);const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([el('log').textContent],{type:'application/json'}));a.download='recession-'+r.date+'.json';a.click();el('export').textContent='Approved';setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
 }catch(e){el('result').innerHTML='<div class="review bad"></div>';el('result').firstChild.textContent=e.message}
}
document.querySelectorAll('[data-month]').forEach(b=>b.onclick=()=>{el('date').value=b.dataset.month;render()});
document.querySelector('aside').onchange=render;el('run').onclick=render;render();
