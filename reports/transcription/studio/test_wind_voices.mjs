import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import {compile,render,tonalVoice,extraSamples,RATE} from './engine.mjs';
const root=new URL('../../../',import.meta.url),here=new URL('./',import.meta.url);
function dominant(a){
 let best={frequency:0,power:0};
 for(let f=210;f<=260;f+=.5){let re=0,im=0;for(let i=5000;i<Math.min(a.length-4000,30000);i++){const w=2*Math.PI*f*i/RATE;re+=a[i]*Math.cos(w);im+=a[i]*Math.sin(w);}const power=re*re+im*im;if(power>best.power)best={frequency:f,power};}
 return best.frequency;
}
const measurements=[];
for(const voice of ['flute','panpipe']){
 const a=tonalVoice(voice,220,1,'test'),b=tonalVoice(voice,247.5,1,'test');
 assert.deepEqual(a,tonalVoice(voice,220,1,'test'));assert.ok(a.every(Number.isFinite));
 assert.ok(Math.max(...a.map(Math.abs))<1);assert.ok(a.some(x=>Math.abs(x)>.1));
 const low=dominant(a),high=dominant(b);assert.ok(Math.abs(low-220)<=2);assert.ok(Math.abs(high-247.5)<=2);
 measurements.push({voice,low_hz:low,high_hz:high});
}
assert.notDeepEqual(tonalVoice('flute',220,1,'test'),tonalVoice('panpipe',220,1,'test'));
const corpus=JSON.parse(await fs.readFile(new URL('data/processed/khipus.json',root),'utf8')),k=corpus.find(k=>k.id==='KH0517');
const s={tracks:[{cord:'p181s1',model:'twist',instrument:'flute'},{cord:'p181s1s1',model:'twist',instrument:'panpipe'},{cord:'p182s1',model:'drums',instrument:'high'}],secondsPerCm:.45,cycle:3.475,alignment:'first',mode:'drums',palette:{},control:{type:'original'}};
const p=compile(k,s),simple=compile(k,{...s,tracks:s.tracks.map(t=>({...t,instrument:'tone'}))});
assert.deepEqual(p.events.map(e=>e.frame),simple.events.map(e=>e.frame));
assert.equal(p.events[3].frequency,247.5);assert.equal(p.events[4].instrument,'panpipe');
const fixed=compile(k,{...s,tracks:[{cord:'p181s1',model:'drums',instrument:'flute'}]});
assert.ok(fixed.events.every(e=>e.frequency===220));
const a=render(p,{high:new Float64Array([0,1,.5,0]),...extraSamples()});assert.ok(a.every(Number.isFinite));
const result={status:'passed',synthetic_voices_distinct:true,deterministic:true,finite_nonzero_audio:true,measured_pitch_peaks:measurements,mixed_three_cord_render:true,source_event_frames_unchanged:true,twist_rules_unchanged:true,strike_mode_repeats_220hz:true};
await fs.writeFile(new URL('wind_voices_validation.json',here),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
