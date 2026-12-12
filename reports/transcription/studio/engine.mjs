import {recordedOrigins} from './layout.mjs?v=2.9';
export const RATE=44100,VERSION='color-drum-studio/1.0';
export const INSTRUMENTS={low:'Low drum',high:'Higher drum',wood:'Woodblock',shaker:'Shaker',click:'Neutral click',tone:'Simple tone',flute:'Flute',panpipe:'Panpipe'};
// Python renderer uses ties-to-even for sample frames. Preserve its rounding.
export const TONAL_VOICES=['tone','flute','panpipe'];
const roundFrame=x=>{const lo=Math.floor(x);return x-lo===.5?lo+(lo%2):Math.round(x);};
const number=(x,fallback)=>Number.isFinite(Number(x))?Number(x):fallback;
export function eligible(c){return c&&c.knots.length>0&&c.knots.every((n,i,a)=>n.eligible&&['E','L','S'].includes(n.type)&&Number.isFinite(n.position_cm)&&(!i||n.position_cm>a[i-1].position_cm));}
export function positionedCord(c){return !!c&&c.knots.length>0&&c.knots.every((n,i,a)=>Number.isFinite(n.position_cm)&&n.position_cm>=0&&(!i||n.position_cm>=a[i-1].position_cm));}
// Deterministic UI starter, never a fitted or historically synchronized combination.
export function starterTracks(k,settings,limit=3){
 return k.cords.filter(c=>eligible(c)&&(settings.mode!=='twist'||c.knots.every(n=>['S','Z'].includes(n.twist)))&&
  .1+(settings.alignment==='origin'?c.knots.at(-1).position_cm:c.knots.at(-1).position_cm-c.knots[0].position_cm)*settings.secondsPerCm+.9<=180)
 .slice(0,limit).map(c=>({cord:c.id,offsetMs:0,muted:false}));
}
function rng(seed){let s=seed>>>0||1;return()=>{s^=s<<13;s^=s>>>17;s^=s<<5;return(s>>>0)/4294967296;};}
function hash(s){let h=2166136261;for(const c of s)h=Math.imul(h^c.charCodeAt(0),16777619);return h>>>0;}
export function compile(k,settings){
 const speed=number(settings.secondsPerCm,.45);if(speed<=0||speed>3)throw Error('Seconds per centimeter must be between 0 and 3.');
 const active=settings.tracks.filter(t=>!t.muted);if(!active.length)throw Error('Add at least one measured cord to listen.');
 const origins=settings.alignment==='attachment'?recordedOrigins(k.cords):null;
 const shift=Math.max(0,...active.map(t=>-number(t.offsetMs,0)/1000));let events=[],tracks=[];
 for(const t of active){
  const c=k.cords.find(c=>c.id===t.cord);if(!(settings.includeUnresolved?positionedCord(c):eligible(c)))throw Error(`${t.cord}: this full cord has missing, grouped or special-type knot measurements. Inspect its source record; no missing hits will be guessed.`);
  const mode=['drums','twist','count'].includes(t.model)?t.model:settings.mode;
  const chosenInstrument=INSTRUMENTS[t.instrument]?t.instrument:(settings.palette[c.color]||(INSTRUMENTS[settings.defaultInstrument]?settings.defaultInstrument:'click'));
  const instrument=mode==='twist'&&!TONAL_VOICES.includes(chosenInstrument)?'tone':chosenInstrument;
  if(mode==='twist'&&c.knots.some(n=>!['S','Z'].includes(n.twist)))throw Error(`${c.id}: knot twist is unrecorded; use the drum model for this cord.`);
  if(mode==='count'&&c.knots.some(n=>!Number.isInteger(n.count_or_turns)||n.count_or_turns<1||220*Math.pow(9/8,n.count_or_turns-1)>20000))throw Error(c.id+': turn/count pitch needs a recorded positive integer in the audible range.');
  let gaps=c.knots.slice(1).map((n,i)=>n.position_cm-c.knots[i].position_cm);
  if(settings.control?.type==='shuffle'){
   const random=rng(number(settings.control.seed,42)^hash(c.id));gaps=gaps.slice();for(let i=gaps.length-1;i>0;i--){let j=Math.floor(random()*(i+1));[gaps[i],gaps[j]]=[gaps[j],gaps[i]];}
  }
  const originCm=origins?origins.get(c.id):0;if(origins&&!Number.isFinite(originCm))throw Error(c.id+': parent attachment depth is missing or ambiguous; exact physical playback is unavailable.');
  let relative=settings.alignment==='attachment'?originCm+c.knots[0].position_cm:settings.alignment==='origin'?c.knots[0].position_cm:0,rank=0;const times=[];
  for(let i=0;i<c.knots.length;i++){
   if(i){relative+=gaps[i-1];const a=c.knots[i-1].twist,b=c.knots[i].twist;rank+=(a==='Z'?1:0)-(b==='Z'?1:0);}
   if(mode==='count')rank=c.knots[i].count_or_turns-1;
   const when=Number((.1+shift+number(t.offsetMs,0)/1000+relative*speed).toFixed(10));times.push(when);
   events.push({cord:c.id,index:i,id:`${k.id}:${c.id}:token${i}`,raw:c.knots[i].raw,color:c.color,type:c.knots[i].type,twist:c.knots[i].twist,
    position:c.knots[i].position_cm,time:when,...(!c.knots[i].eligible?{uncertain:true,interpretation:'one sound per positioned source entry; group not expanded'}:{}),mode,instrument,rank,...(mode==='count'?{countOrTurns:c.knots[i].count_or_turns,pitchMapping:'220 Hz × (9/8)^(count−1)'}:{}),frequency:mode==='drums'&&TONAL_VOICES.includes(instrument)?220:220*Math.pow(9/8,rank),gain:Math.max(0,Math.min(2,typeof t.volume==='number'&&Number.isFinite(t.volume)?t.volume:1))});
  }
  tracks.push({cord:c.id,color:c.color,mode,times,...(origins?{originCm,originTime:.1+shift+number(t.offsetMs,0)/1000+originCm*speed}: {})});
 }
 let last=Math.max(...events.map(e=>e.time)),period=number(settings.cycle,0);
 if(!period)period=last+.9;
 if(period<=last)throw Error(`The last strike is at ${last.toFixed(3)}s. Increase the loop length or choose Auto.`);
 if(period>180)throw Error('This loop exceeds 180 seconds. Reduce seconds/cm or select a shorter cord set.');
 const frames=roundFrame(period*RATE);
 for(let i=0;i<events.length;i++){
  const e=events[i],next=events.slice(i+1).find(n=>n.cord===e.cord&&n.time>e.time);e.duration=next?next.time-e.time:.6;e.frame=roundFrame(e.time*RATE);
 }
 return {events,tracks,period:frames/RATE,frames,mode:new Set(events.map(e=>e.mode)).size>1?'mixed':events[0].mode,control:settings.control?.type||'original',secondsPerCm:speed,alignment:settings.alignment,commonShift:shift};
}
export function extraSamples(){
 const result={};for(const name of ['wood','shaker','click']){
  const length=name==='shaker'?.28:.18,a=new Float64Array(Math.round(length*RATE)),random=rng(hash(name));
  for(let i=0;i<a.length;i++){const t=i/RATE;let y=name==='wood'?(Math.sin(2*Math.PI*750*t)+.45*Math.sin(2*Math.PI*1120*t))*Math.exp(-t/.025):name==='shaker'?(random()*2-1)*Math.exp(-t/.065):Math.sin(2*Math.PI*1000*t)*Math.exp(-t/.014);a[i]=y*Math.min(1,t/.001)*Math.min(1,(length-t)/.012);}
  let peak=0;for(const x of a)peak=Math.max(peak,Math.abs(x));for(let i=0;i<a.length;i++)a[i]/=peak;result[name]=a;
 }return result;
}
// Illustrative wind synthesis: no sampled or historically reconstructed instrument.
export function tonalVoice(voice,frequency,duration,seed='wind'){
 const n=Math.max(3,Math.round(duration*.97*RATE)),sample=new Float64Array(n);
 if(!['flute','panpipe'].includes(voice)){
  for(let i=0;i<n;i++){const t=i/RATE,a=Math.min(1,i/(.012*RATE)),r=Math.min(1,(n-1-i)/(.035*RATE));sample[i]=(Math.sin(2*Math.PI*frequency*t)+.13*Math.sin(4*Math.PI*frequency*t))/1.13*a*r;}
  return sample;
 }
 const random=rng(hash(seed+voice)),flute=voice==='flute';let phase=0,airFast=0,airSlow=0;
 for(let i=0;i<n;i++){
  const t=i/RATE,vibrato=Math.min(1,t/.25)*.003*Math.sin(2*Math.PI*(flute?5.1:4.4)*t);
  phase+=2*Math.PI*frequency/RATE*(1+vibrato);
  const noise=random()*2-1;airFast+=.25*(noise-airFast);airSlow+=.035*(airFast-airSlow);const air=airFast-airSlow;
  const body=flute?(Math.sin(phase)+.16*Math.sin(2*phase)+.025*Math.sin(3*phase))/1.185:(Math.sin(phase)+.14*Math.sin(3*phase)+.05*Math.sin(5*phase))/1.19;
  const attack=Math.min(1,t/(flute?.035:.018)),release=Math.min(1,(n-1-i)/((flute?.055:.075)*RATE));
  sample[i]=(.8*body+(flute?.06:.18+.22*Math.exp(-t/.07))*air)*attack*release*(flute?1:.72+.28*Math.exp(-t/.5));
 }
 return sample;
}
export function render(plan,samples){
 // A fixed unity-level reference preserves balance instead of normalizing quiet cords back up.
 const mix=new Float64Array(plan.frames),reference=new Float64Array(plan.frames);
 for(const e of plan.events){
  let sample;const pitched=['twist','count'].includes(e.mode||plan.mode);
  if((pitched&&e.mode!=='count')||TONAL_VOICES.includes(e.instrument))sample=tonalVoice(e.instrument,pitched?e.frequency:220,e.duration,e.id);
  else {sample=samples[e.instrument]||samples.click;if(e.mode==='count'){const ratio=e.frequency/220,shifted=new Float64Array(Math.max(1,Math.ceil(sample.length/ratio)));for(let j=0;j<shifted.length;j++){const at=j*ratio,i=Math.floor(at),f=at-i;shifted[j]=(sample[i]||0)*(1-f)+(sample[i+1]||0)*f;}sample=shifted;}}
  const level=e.gain??1;
  for(let i=0;i<sample.length;i++){const frame=(e.frame+i)%plan.frames;reference[frame]+=sample[i];mix[frame]+=sample[i]*level;}
 }
 let peak=0;for(const v of reference)peak=Math.max(peak,Math.abs(v));if(!peak)throw Error('There are no audible events in this selection.');
 let after=0;for(const v of reference)after=Math.max(after,Math.abs(Math.tanh(v*3/peak)));
 const gain=.95/after;for(let i=0;i<mix.length;i++)mix[i]=Math.tanh(mix[i]*3/peak)*gain;
 return mix;
}

export function wav(samples){
 const b=new ArrayBuffer(44+samples.length*2),v=new DataView(b);const text=(at,s)=>[...s].forEach((c,i)=>v.setUint8(at+i,c.charCodeAt(0)));
 text(0,'RIFF');v.setUint32(4,b.byteLength-8,true);text(8,'WAVE');text(12,'fmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,RATE,true);v.setUint32(28,RATE*2,true);v.setUint16(32,2,true);v.setUint16(34,16,true);text(36,'data');v.setUint32(40,samples.length*2,true);
 for(let i=0;i<samples.length;i++)v.setInt16(44+i*2,Math.round(Math.max(-1,Math.min(1,samples[i]))*32767),true);return b;
}
