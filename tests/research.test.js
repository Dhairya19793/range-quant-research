const assert=require('node:assert/strict');const R=require('../research.js');
const rows=Array.from({length:280},(_,i)=>({date:String(i),close:100*Math.exp(.0005*i+.02*Math.sin(i/7))}));
const flat=Array.from({length:100},(_,i)=>({date:String(i),close:100}));
let a=R.simulate(rows,{model:'bootstrap',paths:300}),b=R.simulate(rows,{model:'bootstrap',paths:300});assert.deepEqual(a.series,b.series);assert(Math.abs(a.up+a.down+a.flat-1)<1e-10);
for(const model of ['bootstrap','block','gbm']){const x=R.simulate(rows,{model,paths:300});assert(x.series.every(s=>s[0]<=s[1]&&s[1]<=s[2]));assert(x.series.every(s=>s.every(Number.isFinite)))}
assert.equal(R.simulate(flat,{paths:100}).flat,1);
let v=R.validate(rows,{lookback:63,horizon:21,paths:100});assert(v.tests.length>5);assert(v.brier>=0&&v.brier<=1);assert.equal(v.baseline,.25);assert(v.coverage>=0&&v.coverage<=1);assert.throws(()=>R.validate(rows.slice(0,50),{lookback:63,horizon:21}));
const full=R.validate(rows,{lookback:63,horizon:21,paths:100}),partial=R.validate(rows.slice(0,170),{lookback:63,horizon:21,paths:100});assert.deepEqual(full.tests.slice(0,partial.tests.length),partial.tests);
let t=R.strategy(rows,{lookback:63,horizon:21,threshold:0,costBps:0,paths:100});assert(t.trades.length>0);assert(t.trades.every(x=>Number(x.signal)<Number(x.entry)));let cost=R.strategy(rows,{lookback:63,horizon:21,threshold:0,costBps:100,paths:100});assert(cost.return<t.return);assert.equal(R.strategy(rows,{lookback:63,horizon:21,threshold:2,paths:100}).trades.length,0);
let x=R.simulate(flat,{paths:100,shock:-.1});assert(Math.abs(x.series.at(-1)[1]-90)<1e-8);assert.equal(x.down,1);
console.log('Research engine: validation, models, risk and strategy checks passed');
