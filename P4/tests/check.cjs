const fs=require('fs'),assert=require('assert'),{review}=require('../app/engine.js');
const d=JSON.parse(fs.readFileSync(__dirname+'/../app/snapshot.js','utf8').split('macro=')[1].split(';')[0]);
assert.equal(Object.keys(d.v).length,213);
for(const k of Object.keys(d.v))assert.equal(review(d,k).row.XGB,d.v[k].XGB);
assert(review(d,'2007-06').issues.length);
assert(!review(d,'2019-12').issues.length);
for(const m of ['1990-01','2013-10','2019-01','2019-02','2025-01'])assert.throws(()=>review(d,m));
for(const a of ['revision','suppress','invent'])assert(review(d,'2019-12',a).issues.length);
console.log('10 scenarios and 213 archived predictions passed')
