// Integration checks against previously committed source-linked listening artifacts.
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import {compile,render,wav,eligible,extraSamples,starterTracks} from './engine.mjs';
const root=new URL('../../../',import.meta.url),here=new URL('./',import.meta.url);
const read=async p=>JSON.parse(await fs.readFile(new URL(p,root),'utf8'));
const corpus=await read('data/processed/khipus.json'),k=corpus.find(x=>x.id==='KH0517');
const raw=JSON.stringify(k),b=await fs.readFile(new URL('assets/drum_samples.f64',here));
const v=new Float64Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)),n=v.length/2;
const samples={low:v.slice(0,n),high:v.slice(n),...extraSamples()};
const settings={tracks:['p181s1','p181s1s1','p182s1'].map(cord=>({cord,offsetMs:0,muted:false})),secondsPerCm:.45,cycle:3.475,alignment:'first',mode:'drums',palette:{AB:'low','W:AB':'high'},control:{type:'original',seed:42}};
const variants=await read('reports/transcription/audio/2026-12-11/KH0517_three_cord_offsets_v1/variants.json');
let worst=0;
for(const x of variants){
 const s=structuredClone(settings);s.tracks[1].offsetMs=x.b_offset_ms;s.tracks[2].offsetMs=x.c_offset_ms;
 const p=compile(k,s),actual=Buffer.from(wav(render(p,samples))),expected=await fs.readFile(new URL(x.audio.path,root));
 assert.equal(p.frames,x.cycle_frames);assert.equal(p.events.length,12);assert.equal(actual.length,expected.length);
 p.events.forEach((e,i)=>assert.equal(e.frame,x.events[i].onset_frame));
 for(let i=44;i<actual.length;i+=2)worst=Math.max(worst,Math.abs(actual.readInt16LE(i)-expected.readInt16LE(i)));
 assert.ok(worst<=1,'Source-renderer parity must be within one PCM quantization unit.');
}
const gaps=p=>p.tracks.map(t=>t.times.slice(1).map((x,i)=>+(x-t.times[i]).toFixed(8)));
const original=compile(k,settings),shuffled=compile(k,{...settings,control:{type:'shuffle',seed:17}});
assert.deepEqual(gaps(original).map(a=>a.sort()),gaps(shuffled).map(a=>a.sort()));
assert.deepEqual(shuffled,compile(k,{...settings,control:{type:'shuffle',seed:17}}));
const shifted=structuredClone(settings);shifted.tracks[2].offsetMs=225;const moved=compile(k,shifted);
assert.deepEqual(gaps(original),gaps(moved));
assert.deepEqual(original.events.slice(0,8),moved.events.slice(0,8));
assert.equal(+(moved.events[8].time-original.events[8].time).toFixed(6),.225);
const bad=k.cords.find(c=>c.knots.length&&!eligible(c));
assert.throws(()=>compile(k,{...settings,tracks:[{cord:bad.id,offsetMs:0}]}),/missing, grouped or special/);
assert.throws(()=>compile(k,{...settings,cycle:.5}),/last strike/);
assert.equal(JSON.stringify(k),raw,'Source records must remain unchanged.');
const p=compile(k,{...settings,mode:'twist'});
assert.deepEqual(p.events.slice(0,4).map(e=>e.rank),[0,0,0,1]); // Z→S ascends.
assert.deepEqual(p.events.slice(4,8).map(e=>e.rank),[0,1,1,1]);
let starterObjects=0,noStarterObjects=0;
for(const object of corpus){
 const options={...settings,cycle:0},before=JSON.stringify(object);options.tracks=starterTracks(object,options);
 assert.deepEqual(options.tracks.map(t=>t.cord),object.cords.filter(eligible).slice(0,3).map(c=>c.id));
 if(options.tracks.length){starterObjects++;assert.ok(compile(object,options).events.length>0);}else noStarterObjects++;
 assert.equal(JSON.stringify(object),before);
}
assert.equal(starterObjects,633);assert.equal(noStarterObjects,44);
const totalPlayable=corpus.reduce((n,k)=>n+k.cords.filter(eligible).length,0);
const summary={status:'passed',reference_conditions:variants.length,reference_frames:153248,max_pcm_difference:worst,source_event_frames_identical:true,offsets_preserve_gaps:true,shuffle_preserves_gap_multisets:true,unresolved_cords_rejected:true,source_unchanged:true,starter_khipus:starterObjects,inspection_only_khipus:noStarterObjects,playable_complete_cords:totalPlayable};
await fs.writeFile(new URL('engine_validation.json',here),JSON.stringify(summary,null,2)+'\n');console.log(JSON.stringify(summary));
