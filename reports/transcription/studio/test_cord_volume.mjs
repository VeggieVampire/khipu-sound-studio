import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import {render,compile} from './engine.mjs';
const here=new URL('./',import.meta.url),root=new URL('../../../',import.meta.url);
// Separated impulses distinguish a real level control from automatic peak normalization.
const p={frames:80,mode:'drums',events:[{frame:0,instrument:'low',gain:1},{frame:20,instrument:'high',gain:1}]},samples={low:new Float64Array([1]),high:new Float64Array([.5])};
const unity=render(p,samples),half=render({...p,events:p.events.map((e,i)=>({...e,gain:i===0?.5:1}))},samples);
assert.ok(half[0]<unity[0]);assert.equal(half[20],unity[20]);
const silence=render({...p,events:p.events.map(e=>({...e,gain:0}))},samples);assert.ok(silence.every(x=>x===0));
const boost=render({...p,events:p.events.map((e,i)=>({...e,gain:i===0?2:1}))},samples);assert.ok(boost[0]>unity[0]);assert.ok(boost.every(x=>Math.abs(x)<1));
const corpus=JSON.parse(await fs.readFile(new URL('data/processed/khipus.json',root),'utf8')),k=corpus.find(k=>k.id==='KH0517');
const s={tracks:[{cord:'p181s1',volume:.4},{cord:'p181s1s1',volume:1.5},{cord:'p182s1'}],secondsPerCm:.45,cycle:3.475,alignment:'first',mode:'drums',palette:{},control:{type:'original'}};
const plan=compile(k,s);assert.deepEqual(plan.events.map(e=>e.gain),[.4,.4,.4,.4,1.5,1.5,1.5,1.5,1,1,1,1]);
const plain=compile(k,{...s,tracks:s.tracks.map(t=>({...t,volume:1}))});assert.deepEqual(plan.events.map(e=>e.frame),plain.events.map(e=>e.frame));
const result={status:'passed',lowering_one_cord_reduces_its_level:true,other_cord_level_unchanged:true,all_zero_is_silence:true,boost_is_bounded:true,default_is_100_percent:true,source_frames_unchanged:true};
await fs.writeFile(new URL('cord_volume_validation.json',here),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
