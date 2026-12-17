const el=id=>document.getElementById(id), pct=x=>(x*100).toFixed(2)+'%';
el('date').innerHTML=Object.keys(snapshot.cov).reverse().map(d=>'<option>'+d+'</option>').join('');
el('assets').innerHTML=snapshot.assets.map((k,i)=>'<label><input type="checkbox" value="'+i+'" checked>'+k+'</label>').join('');
const boxes=Array.from(document.querySelectorAll('#assets input'));
function draw(){
 const sel=boxes.filter(b=>b.checked).map(b=>+b.value);
 el('count').textContent='ETFs ('+sel.length+')';
 try{
 const mode=el('method').selectedIndex;
 const r=supervise(snapshot,el('date').value,sel,el('limit').valueAsNumber/100,mode,el('case').value);
 const flagged=r.issues.length>0, w=r.A[mode], a=r.chosen;
 el('result').innerHTML=`<section><h2>Risk comparison</h2><div class="scroll"><table><thead><tr><th>Strategy</th><th>Est. volatility</th><th>Largest weight</th><th>2008 loss</th><th>2020 loss</th></tr></thead><tbody>${r.stats.map((s,i)=>`<tr class="${mode===i?'active':''}"><td>${s.strategy}</td><td>${pct(s.vol)}</td><td>${s.strategy==='1/N'?'Each':s.top} &nbsp; ${pct(s.max)}</td><td>${pct(s.dd[0])}</td><td>${pct(s.dd[1])}</td></tr>`).join('')}</tbody></table></div><p style="margin-top:12px"><small>Volatility uses trailing returns. Losses show peak-to-trough declines in hypothetical buy-and-hold replays of calendar 2008 and 19 Feb–23 Mar 2020.</small></p></section>
 <div class="review line ${flagged?'bad':''}"><div><h2>${a.strategy} · ${flagged?'Export blocked':'Ready for human review'}</h2>${flagged?r.issues.join(' '):'The selected weights and both losses are within limits.'}</div><button id="save" ${flagged?'disabled':''}>Approve &amp; export</button></div>
 <section><h2>${a.strategy} weights</h2><p>${r.pair[0]} and ${r.pair[1]} move most closely together (correlation ${r.pair[2].toFixed(3)}). ${a.strategy==='1/N'?'Each ETF gets an equal share.':'The largest position is '+a.top+' at '+pct(a.max)+'.'}</p>
 <div class="weights">${ids(w).sort((i,j)=>w[j]-w[i]).map(i=>`<div class="row"><b>${r.names[i]}</b><div class="graphic"><i style="width:${100*w[i]}%"></i></div><span>${pct(w[i])}</span></div>`).join('')}</div>
 <details><summary>All allocations and cluster membership</summary><div class="scroll"><table><tr><th>ETF</th><th>1/N</th><th>GMV</th><th>HRP</th><th>NCO</th></tr>${r.names.map((n,i)=>'<tr><td>'+n+'</td>'+r.A.map(x=>'<td>'+pct(x[i])+'</td>').join('')+'</tr>').join('')}</table></div>${r.groups.map((g,i)=>'<p>Group '+(i+1)+' · '+g.join(', ')+'</p>').join('')}</details></section>
 <section id="log"><h2>Agent activity</h2>
 <p>Supervisor routed ${r.names.length} ETFs for ${r.date} (P3.1).</p><p>Allocation computed four long-only portfolios.</p><p>Stress replayed both windows for ${a.strategy} and found a worst loss of ${pct(Math.max(...a.dd))}.</p><p>Explanation identified the closest pair and ${r.groups.length} NCO groups.</p><p>Risk reviewer checked the 40% cap and ${pct(r.limit)} loss limit. ${flagged?'Vetoed.':'Awaiting approval.'}</p>
 <details><summary>Inspect numeric tool outputs</summary><pre class="mono" id="json"></pre></details></section>`;
 el('json').textContent=JSON.stringify(r,null,2);
 el('save').onclick=()=>{if(flagged)return;r.approved=true;el('json').textContent=JSON.stringify(r,null,2);const b=document.createElement('a');b.href=URL.createObjectURL(new Blob([el('json').textContent],{type:'application/json'}));b.download='portfolio-'+r.date+'.json';b.click();setTimeout(()=>URL.revokeObjectURL(b.href),1000);el('save').textContent='Approved';};
 }catch(err){el('result').innerHTML='<div class="review bad"></div>';el('result').firstChild.textContent=err.message+' Export unavailable.'}
}
el('mix').onclick=()=>{boxes.forEach(b=>b.checked=['SPY','XLK','TLT','GLD','EFA'].includes(snapshot.assets[b.value]));draw()};
el('all').onclick=()=>{boxes.forEach(b=>b.checked=true);draw()};
document.querySelector('aside').oninput=draw;el('run').onclick=draw;draw();
