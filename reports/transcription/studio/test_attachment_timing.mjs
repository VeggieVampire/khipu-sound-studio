import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import {compile} from './engine.mjs';
import {recordedOrigins} from './layout.mjs';
const corpus=JSON.parse(await fs.readFile(new URL('../../../data/processed/khipus.json',import.meta.url),'utf8')),k=corpus.find(k=>k.id==='KH0275');
const settings={tracks:[{cord:'p7',offsetMs:0},{cord:'p7s1',offsetMs:0}],alignment:'attachment',secondsPerCm:.45,cycle:0,mode:'drums',palette:{AB:'low'},control:{type:'original'}};
const p=compile(k,settings);assert.equal(p.tracks[1].originCm,15.5);assert.equal(p.events.find(e=>e.cord==='p7s1').time,8.2);assert.equal(p.events[0].time,2.575);
const childOnly=compile(k,{...settings,tracks:[settings.tracks[1]]});assert.equal(childOnly.events[0].time,8.2);
const offset=compile(k,{...settings,tracks:[{cord:'p7s1',offsetMs:500}]});assert.equal(offset.events[0].time,8.7);
assert.throws(()=>compile(k,{...settings,tracks:[{cord:'p5s1',offsetMs:0}]}),/attachment depth is missing or ambiguous/);
const base=[{id:'a',parent:'primary',length_cm:30,raw:{Position:'(1:10)'}},{id:'b',parent:'a',length_cm:20,raw:{Position:'(1:4)'}},{id:'c',parent:'b',length_cm:10,raw:{}}];assert.equal(recordedOrigins(base).get('c'),14);assert.equal(recordedOrigins([{id:'a',parent:'b'},{id:'b',parent:'a'}]).get('a'),null);
let known=0,unknown=0;for(const k of corpus)for(const d of recordedOrigins(k.cords).values()){if(d===null)unknown++;else {assert.ok(Number.isFinite(d)&&d>=0);known++;}}
const result={status:'passed',KH0275_p7s1:{attachment_cm:15.5,knot_cm:2.5,total_depth_cm:18,time_seconds:8.2,lead_in_seconds:.1,seconds_per_cm:.45},nested_ancestors:true,unselected_ancestors:true,manual_offset_retained:true,unknown_attachments_blocked:true,cycle_safe:true,known_origins:known,unknown_origins:unknown};await fs.writeFile(new URL('./attachment_timing_validation.json',import.meta.url),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
