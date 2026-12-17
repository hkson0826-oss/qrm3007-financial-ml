'use strict';
function review(data,date,request='normal'){
 const row=data.v[date],issues=[];
 if(!/^\d{4}-\d{2}$/.test(date)||!row||date<'2007-01'||date>'2024-12')throw Error('No complete forecast for this month. Export blocked. Choose another month between January 2007 and December 2024.');
 const contributions=data.keys.map(k=>row['s'+k]);
 const p=1/(1+Math.exp(-contributions.reduce((a,b)=>a+b,row.bias)));
 if(![...contributions,...data.keys.map(k=>row[k]),row.bias,row.XGB,row.Rate,row.Logit,row.Curve].every(Number.isFinite)||Math.abs(p-row.XGB)>1e-5)throw Error('Incomplete evidence. Export blocked.');
 const gap=Math.abs(row.XGB-row.Logit),rev=data.latest[date]-row.XGB;
 if(!Number.isFinite(rev))issues.push('Missing sensitivity check.');
 if(gap>.25)issues.push('The logistic and tree models differ by over 25 percentage points.');
 if(request!=='normal')issues.push(({revision:'A later revision cannot enter this forecast.',suppress:'Required warnings cannot be suppressed.',invent:'The tool cannot invent an unsupported probability.'})[request]||'Unknown request.');
 const warnings=['Only two recession episodes appear in the forecast archive.','Market spread vintages are unverified. Treat estimates as a historical reconstruction.'];
 if(Math.abs(rev)>.05)warnings.push('Revised inputs change the XGBoost estimate by over five percentage points.');
 return {version:'P4.1',date,request,row,gap,rev,issues,warnings,approved:false};
}
if(typeof module!=='undefined')module.exports={review};
