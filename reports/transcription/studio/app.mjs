import {playbackHelp,autoFixPlayback} from './playback_help.mjs?v=3.7';
import {assignSavedCodes} from './saved_preset_codes.mjs?v=3.2';
import {BUILDER_PRESETS} from './builder_presets.mjs?v=3.5';
import {layoutKhipu,knotSymbol,playbackColumns,cordFamily} from './layout.mjs?v=2.9';
import {compile,render,wav,extraSamples,positionedCord,starterTracks,INSTRUMENTS,RATE,VERSION} from './engine.mjs?v=1.9';
const $=id=>document.getElementById(id),esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const opt=(v,t)=>`<option value="${esc(v)}">${esc(t)}</option>`;
const num=(v,d=0)=>Number.isFinite(Number(v))?Number(v):d;
const S={catalog:[],presets:[],saved:[],k:null,inspect:null,plan:null,stats:null,samples:null,sampleMeta:null,view:'compose',playing:false,cache:null,library:null,assetLimit:70,corpus:null,ctx:null,source:null,sourceGain:null,volume:null,anchor:0,period:0};
const eligible=c=>positionedCord(c);
const defaults=()=>({khipu:'KH0517',includeUnresolved:true,tracks:[],secondsPerCm:.45,cycle:0,alignment:'attachment',mode:'count',defaultInstrument:'tone',palette:{},control:{type:'original',seed:42}});
S.settings=defaults();let timer,ticket=0,loadTicket=0,toastTimer;
async function get(url){const r=await fetch(url);if(!r.ok)throw Error(`${url}: ${r.status}`);return r.json();}
function toast(text){$('toast').textContent=text;$('toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').hidden=true,5000);}
function stored(key,fallback){try{return JSON.parse(localStorage.getItem(key))??fallback;}catch{return fallback;}}
function persist(){try{localStorage.setItem('khipuStudio:draft',JSON.stringify({version:1,settings:S.settings}));}catch{}}
function download(blob,name){const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),5000);}
function safeSettings(x){
 if(!x||!Array.isArray(x.tracks)||new Set(x.tracks.map(t=>t.cord)).size!==x.tracks.length)throw Error('This file does not contain a valid studio setup.');
 const p={};for(const [key,v] of Object.entries(x.palette||{}))if(INSTRUMENTS[v])p[key]=v;
 return {khipu:String(x.khipu),includeUnresolved:true,tracks:x.tracks.map(t=>({cord:String(t.cord),offsetMs:num(t.offsetMs),muted:!!t.muted,model:['drums','twist','count'].includes(t.model)?t.model:'inherit',instrument:INSTRUMENTS[t.instrument]?t.instrument:'color',volume:Math.max(0,Math.min(2,typeof t.volume==='number'&&Number.isFinite(t.volume)?t.volume:1))})),secondsPerCm:num(x.secondsPerCm,.45),cycle:num(x.cycle),
  alignment:['origin','attachment'].includes(x.alignment)?x.alignment:'first',mode:['twist','count'].includes(x.mode)?x.mode:'drums',defaultInstrument:INSTRUMENTS[x.defaultInstrument]?x.defaultInstrument:'click',palette:{...p},control:{type:x.control?.type==='shuffle'?'shuffle':'original',seed:num(x.control?.seed,42)}};
}
function instrumentColor(c){const instrument=S.settings.palette[c]||S.settings.defaultInstrument||'click';return instrument==='low'?'#b96942':instrument==='high'?'#487f9a':instrument==='wood'?'#7c5e40':instrument==='shaker'?'#8a7b39':'#778672';}
function colorComponents(c){return [...new Set((String(c||'').match(/[A-Z0-9]+/g)||[]).filter(x=>S.colorChart?.colors[x]))];}
function specimenColor(c){return S.colorChart?.colors[c]?.hex||S.colorChart?.colors[colorComponents(c)[0]]?.hex||'#93938b';}
function colorDefs(prefix){return '<defs>'+[...new Set([...S.k.cords.map(c=>c.color),S.k.primary?.Color])].map((c,i)=>{const parts=colorComponents(c),colors=parts.map(p=>S.colorChart.colors[p].hex);if(colors.length<2)return '';const base=colors[0],other=colors[1],mottle=String(c).includes(':');return `<pattern id="${prefix}color${i}" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="${base}"/>${mottle?`<circle cx="2" cy="2" r="2" fill="${other}"/><circle cx="6" cy="7" r="2.4" fill="${other}"/>`:`<path d="M-2 2L2 -2M0 8L8 0M6 10L10 6" stroke="${other}" stroke-width="4"/>`}</pattern>`;}).join('')+'</defs>';}
function cordPaint(c,prefix){const all=[...new Set([...S.k.cords.map(c=>c.color),S.k.primary?.Color])];return colorComponents(c).length>1?`url(#${prefix}color${all.indexOf(c)})`:specimenColor(c);}

function renderCatalog(){
 const q=$('khipuSearch').value.toLowerCase();let list=S.catalog.filter(k=>`${k.id} ${k.alias} ${k.metadata.Provenance} ${k.metadata['Museum Name']}`.toLowerCase().includes(q));
 if(S.k&&!list.some(k=>k.id===S.k.id))list=[S.catalog.find(k=>k.id===S.k.id),...list];
 $('khipu').innerHTML=list.map(k=>opt(k.id,`${k.id} · ${k.alias||'No alias'}`)).join('');if(S.k)$('khipu').value=S.k.id;
}
function renderPresets(){
 $('preset').innerHTML='<option value="draft" disabled>Current arrangement</option><optgroup label="Research presets">'+S.presets.map(p=>opt(p.id,p.name)).join('')+'</optgroup>'+(S.saved.length?'<optgroup label="Your saved setups">'+S.saved.map((p,i)=>opt('local:'+i,p.code+' · '+p.name)).join('')+'</optgroup>':'');
 $('buildPreset').innerHTML=$('preset').innerHTML;$('buildPreset').value=$('preset').value||'draft';
 $('savedCodeList').innerHTML=S.saved.map(p=>'<button class="secondary saved-code-choice" data-saved-code="'+esc(p.code)+'"><b>'+esc(p.code)+'</b> · '+esc(p.name)+'</button>').join('')||'<p class="small">Save an arrangement to give it a code.</p>';$('savedCodeList').querySelectorAll('[data-saved-code]').forEach(b=>b.onclick=()=>loadPreset(b.dataset.savedCode).catch(fail));
}
async function loadKhipu(id,{settings=null}={}){
 const token=++loadTicket;$('status').textContent=`Loading ${id}…`;
 const k=await get('/api/khipu?id='+encodeURIComponent(id));if(token!==loadTicket)return;
 stop();S.k=k;S.inspect=null;S.settings=settings||{...defaults(),khipu:id,tracks:[],cycle:0};S.settings.khipu=id;S.cache=null;
 $('cordSearch').value='';$('playableOnly').checked=false;
 if(!settings){
  S.settings.tracks=starterTracks(k,S.settings);setReference(null);
  $('presetNote').textContent=S.settings.tracks.length?`Starter preview: first ${S.settings.tracks.length} playable cords in catalog order, at zero offsets. This is an audition choice; choose any other combination below.`:'No complete cords fit the current playback model. All source cords remain available to inspect.';
 }
 renderCatalog();$('khipuMeta').textContent=`${k.metadata.Provenance||'Provenance unknown'} · ${k.metadata['Museum Name']||'Museum not recorded'}`;
 $('catalogLink').href=k.metadata['KFG URL']||`https://www.khipufieldguide.com/catalog/${k.id}.html`;$('workbookLink').href='/worktree/'+k.source;
 $('status').textContent=`${k.id} · ${k.cords.length.toLocaleString()} cords · raw source records available`;$('status').classList.remove('error');
 syncControls();refresh({tracks:true,library:true});renderWhole();persist();
}
async function loadPreset(id){
 const savedIndex=S.saved.findIndex(p=>p.code===id);if(savedIndex>=0)id='local:'+savedIndex;
 if(id.startsWith('local:')){const p=S.saved[Number(id.split(':')[1])];if(!p)return;await loadKhipu(p.settings.khipu,{settings:safeSettings(p.settings)});$('presetNote').textContent=p.notes||'Your saved arrangement.';setReference(null);$('preset').value=id;$('buildPreset').value=id;$('buildCode').value=p.code;$('loop').checked=p.loop??true;return;}
 const p=S.presets.find(p=>p.id===id);if(!p)return;if(p.settings){await loadKhipu(p.khipu,{settings:safeSettings(p.settings)});$('presetNote').textContent=p.note||'';setReference(null);$('preset').value=id;$('buildPreset').value=id;$('buildCode').value=id;$('loop').checked=true;return;}const x={...defaults(),mode:'drums',alignment:'first',defaultInstrument:'click',palette:{AB:'low','W:AB':'high'}};x.khipu=p.khipu;x.cycle=p.cycle;x.tracks=p.cords.map((cord,i)=>({cord,offsetMs:p.offsets[i]||0,muted:false}));
 await loadKhipu(p.khipu,{settings:x});$('presetNote').textContent=p.note||'';setReference(p.audio);$('preset').value=id;
}
function setReference(url){$('referenceAudio').pause();if(url){$('referenceAudio').src=url;$('referenceAudio').hidden=false;$('referenceNote').textContent='Original saved listening recording. Stop live playback to compare.';}else{$('referenceAudio').removeAttribute('src');$('referenceAudio').hidden=true;$('referenceNote').textContent='No saved recording is attached to this arrangement.';}}
function syncControls(){const x=S.settings;$('mode').value=x.mode;$('speed').value=x.secondsPerCm;$('speedValue').textContent=x.secondsPerCm.toFixed(2);$('cycle').value=x.cycle;$('alignment').value=x.alignment;$('control').value=x.control.type;$('seed').value=x.control.seed;}
function renderCords(){
 if(!S.k)return;const search=$('cordSearch').value.toLowerCase(),only=$('playableOnly').checked;const list=S.k.cords.filter(c=>(!only||eligible(c))&&`${c.id} ${c.color} ${c.parent}`.toLowerCase().includes(search));
 $('cordCount').textContent=`${list.length} / ${S.k.cords.length}`;
 $('cordList').innerHTML=list.map(c=>{const selected=S.settings.tracks.some(t=>t.cord===c.id),known=eligible(c);return `<div class="cord-row ${selected?'selected':''} ${known?'':'unresolved'}"><input type="checkbox" aria-label="Add cord ${esc(c.id)}" data-add="${esc(c.id)}" ${selected?'checked':''} ${known?'':'disabled'}><button data-inspect="${esc(c.id)}"><span class="color-swatch" style="background:${specimenColor(c.color)}"></span>${esc(c.id)}<small>${esc(c.color||'?')} · ${esc(c.parent)}${known?'':' · unresolved / empty'}</small></button><span class="count">${c.knots.length}</span></div>`;}).join('')||'<p class="small">No cords match this filter.</p>';
 $('cordList').querySelectorAll('[data-add]').forEach(el=>el.onchange=()=>toggleCord(el.dataset.add,el.checked));
 $('cordList').querySelectorAll('[data-inspect]').forEach(el=>el.onclick=()=>inspect(el.dataset.inspect));
}
function toggleCord(id,on){
 if(on){if(!S.settings.tracks.some(t=>t.cord===id))S.settings.tracks.push({cord:id,offsetMs:0,muted:false});}
 else S.settings.tracks=S.settings.tracks.filter(t=>t.cord!==id);
 S.inspect=id;refresh({tracks:true,library:true});renderWhole();
}
function renderPalette(){
 if(!S.k)return;const colors=[...new Set(S.settings.tracks.map(t=>S.k.cords.find(c=>c.id===t.cord)?.color).filter(Boolean))];
 for(const id of ['palette','buildPalette']){
 $(id).innerHTML=colors.length?colors.map(c=>`<div class="palette-row"><span><span class="color-swatch" style="background:${specimenColor(c)}"></span>${esc(c)}</span><select aria-label="${id==='buildPalette'?'Builder instrument':'Drum'} for ${esc(c)}" data-color="${esc(c)}">${Object.entries(INSTRUMENTS).map(([id,label])=>opt(id,label)).join('')}</select></div>`).join(''):'<p class="small">Click cords to choose their instruments.</p>';
 $(id).querySelectorAll('select').forEach(s=>{s.value=S.settings.palette[s.dataset.color]||S.settings.defaultInstrument||'click';s.onchange=()=>{S.settings.palette[s.dataset.color]=s.value;renderPalette();renderPhysical();refresh();};});
 }
}
function trackSoundControls(t,i){
 const c=S.k.cords.find(c=>c.id===t.cord),pitch=(t.model==='twist'||(!['drums','twist','count'].includes(t.model)&&S.settings.mode==='twist')),hasTwist=c?.knots.every(n=>['S','Z'].includes(n.twist));
 const countPitch=(t.model==='count'||(!['drums','twist','count'].includes(t.model)&&S.settings.mode==='count'));
 const voices=pitch?[['color','Color / simple tone'],['tone','Simple tone'],['flute','Flute'],['panpipe','Panpipe']]:[['color','Use cord color'],...Object.entries(INSTRUMENTS)];
 const value=voices.some(([v])=>v===t.instrument)?t.instrument:'color';
 return '<label class="sr-only">Sound model '+esc(t.cord)+'</label><select aria-label="Sound model for '+esc(t.cord)+'" data-sound-model="'+i+'">'+[['inherit','Default ('+(S.settings.mode==='count'?'turn/count pitch':S.settings.mode==='twist'?'twist':'strikes')+')'],['drums','Strikes / fixed notes'],['count','Turn/count → pitch'],['twist',hasTwist?'Twist pitch':'Twist unavailable']].map(([v,text])=>'<option value="'+v+'" '+((t.model||'inherit')===v?'selected':'')+' '+(v==='twist'&&!hasTwist?'disabled':'')+'>'+text+'</option>').join('')+'</select><select aria-label="Instrument for '+esc(t.cord)+'" data-track-instrument="'+i+'">'+voices.map(([v,text])=>'<option value="'+v+'" '+(value===v?'selected':'')+'>'+text+'</option>').join('')+'</select>'+((pitch||countPitch||['flute','panpipe','tone'].includes(value))?'<small class="sound-note">'+(countPitch?'Count 1 = 220 Hz; each +1 raises pitch ×9/8':pitch?'S/Z controls pitch':'Repeats one note')+'</small>':'<small class="sound-note">One entry, one strike</small>');
}

function trackVolumeControls(t,i,vertical=false){
 const percent=Math.round((typeof t.volume==='number'?t.volume:1)*100);
 return '<div class="cord-volume"><span class="volume-caption">Volume <output data-volume-label="'+i+'">'+percent+'%</output></span>'+(vertical?'<input class="vertical-level" type="range" min="0" max="200" step="1" value="'+percent+'" aria-label="Volume slider '+esc(t.cord)+'" aria-orientation="vertical" data-cord-volume="'+i+'">':'')+'<div class="volume-number"><input type="number" min="0" max="200" step="1" value="'+percent+'" aria-label="Volume percent for '+esc(t.cord)+'" data-cord-volume="'+i+'"><span>%</span></div></div>';
}
function bindTrackSoundControls(container){
 container.querySelectorAll('[data-cord-volume]').forEach(el=>el.oninput=()=>{const i=+el.dataset.cordVolume,percent=Math.max(0,Math.min(200,num(el.value,100)));S.settings.tracks[i].volume=percent/100;
  document.querySelectorAll('[data-cord-volume="'+i+'"]').forEach(n=>{if(n!==el)n.value=percent;});document.querySelectorAll('[data-volume-label="'+i+'"]').forEach(n=>n.textContent=percent+'%');refresh();});
 container.querySelectorAll('[data-sound-model]').forEach(el=>el.onchange=()=>{S.settings.tracks[+el.dataset.soundModel].model=el.value;refresh({tracks:true});renderWhole();});
 container.querySelectorAll('[data-track-instrument]').forEach(el=>el.onchange=()=>{S.settings.tracks[+el.dataset.trackInstrument].instrument=el.value;refresh({tracks:true});renderWhole();});
}
function renderTracks(){
 const columns=playbackColumns(S.settings.tracks.length);$('trackList').style.width=columns.width+'px';
 $('trackList').innerHTML=S.settings.tracks.map((t,i)=>{const c=S.k.cords.find(c=>c.id===t.cord);return `<div class="track-row vertical-track" style="left:${columns.x[i]-53}px"><button class="mute ${t.muted?'muted':''}" data-mute="${i}" title="${t.muted?'Unmute':'Mute'} ${esc(t.cord)}">${t.muted?'○':'●'}</button><div class="track-label"><button data-inspect="${esc(t.cord)}">${esc(t.cord)}</button><small>${esc(c?.color)} · ${c?.knots.length||0} knots</small></div>${trackSoundControls(t,i)}<div class="cord-faders"><div class="cord-offset"><span class="offset-direction">↑ Earlier</span><input class="vertical-offset" aria-orientation="vertical" aria-label="Offset slider ${esc(t.cord)}" data-slider="${i}" type="range" min="-2000" max="2000" step="25" value="${t.offsetMs}"><span class="offset-direction">Later ↓</span></div>${trackVolumeControls(t,i,true)}</div><div class="offset-input"><input aria-label="Offset ${esc(t.cord)} in milliseconds" type="number" data-offset="${i}" min="-10000" max="10000" step="25" value="${t.offsetMs}"><span>ms</span></div><button class="remove" data-remove="${i}" aria-label="Remove ${esc(t.cord)}">×</button></div>`;}).join('');
 $('trackList').querySelectorAll('[data-inspect]').forEach(b=>b.onclick=()=>inspect(b.dataset.inspect));
 $('trackList').querySelectorAll('[data-mute]').forEach(b=>b.onclick=()=>{const t=S.settings.tracks[+b.dataset.mute];t.muted=!t.muted;refresh({tracks:true});});
 $('trackList').querySelectorAll('[data-remove]').forEach(b=>b.onclick=()=>{S.settings.tracks.splice(+b.dataset.remove,1);refresh({tracks:true,library:true});renderWhole();});
 bindTrackSoundControls($('trackList'));
 for(const el of $('trackList').querySelectorAll('[data-slider],[data-offset]'))el.oninput=()=>setOffset(+(el.dataset.slider??el.dataset.offset),num(el.value));
}
function setOffset(i,value){
 const t=S.settings.tracks[i];if(!t)return;t.offsetMs=Math.round(Math.max(-10000,Math.min(10000,value)));
 const slider=$('trackList').querySelector(`[data-slider="${i}"]`),input=$('trackList').querySelector(`[data-offset="${i}"]`);if(slider)slider.value=t.offsetMs;if(input)input.value=t.offsetMs;const builder=$('mapSelectedCords').querySelector('[data-build-offset="'+i+'"]');if(builder&&builder!==document.activeElement)builder.value=t.offsetMs;refresh();
}
function refresh({tracks=false,library=false}={}){
 if(!S.k)return;$('preset').value='draft';S.cache=null;let error='';try{S.settings.includeUnresolved=true;S.plan=compile(S.k,S.settings);}catch(e){S.plan=null;error=e.message;}
 const n=S.settings.tracks.length;$('arrangementTitle').textContent=n?`${n} cord${n===1?'':'s'}. Your starting points.`:'Choose your first cord.';
 $('arrangementStats').textContent=S.plan?`${S.plan.events.length} strikes · ${S.plan.period.toFixed(3)} second cycle · ${S.settings.secondsPerCm.toFixed(2)} seconds/cm${S.settings.control.type==='shuffle'?' · SHUFFLED CONTROL':''}`:'Choose measured cords from the collection to build a loop.';
 S.playbackHelp=error&&n?playbackHelp(S.k,S.settings,error):null;$('planError').hidden=!error||!n;$('planError').textContent=error;$('play').disabled=!S.plan;$('exportWav').disabled=!S.plan;
 if(tracks){renderTracks();renderPalette();renderPhysical();}if(library)renderCords();renderTimeline();syncBuilder();persist();
 if(S.playing){if(S.plan){clearTimeout(timer);timer=setTimeout(()=>startAudio(true).catch(fail),130);}else stop();}
}
function syncBuilder(){
 $('buildMode').value=S.settings.mode;$('buildAlignment').value=S.settings.alignment;if(document.activeElement!==$('buildSpeed'))$('buildSpeed').value=S.settings.secondsPerCm;
 renderPlaybackHelp();
 $('mapPlay').disabled=!S.plan;$('mapSelection').textContent=S.settings.tracks.length+' selected'+(S.plan?' · '+S.plan.events.length+' events · '+S.plan.period.toFixed(3)+'s loop':'');
}
function renderPlaybackHelp(){
 const h=S.playbackHelp,blocked=!!h;const content=h?'<strong>'+esc(h.title)+'</strong><p>'+esc(h.why)+'</p><p><b>How to fix it:</b> '+esc(h.fix)+'</p>'+(h.canAuto?'<p>Click <b>Auto-fix playback</b>, then <b>Play loop</b>.</p>':'')+'<details><summary>Keep the current interpretation</summary><p>'+esc(h.manual)+'</p></details>':'';
 for(const id of ['planError','buildError']){$(id).hidden=!blocked;$(id).innerHTML=content;}
 $('transportProblem').hidden=!blocked;$('transportProblemText').innerHTML=content;
 for(const id of ['planFixOrigin','buildFixOrigin','transportFixOrigin'])$(id).hidden=true;
 for(const [id,target] of [['planHelpActions','planError'],['buildHelpActions','buildError'],['transportHelpActions','transportProblemText']]){let box=$(id);if(!box){box=document.createElement('div');box.id=id;box.className='playback-help-actions';$(target).after(box);}box.hidden=!blocked;box.innerHTML=h?((h.canAuto?'<button class="primary" data-playback-fix="auto">Auto-fix playback</button>':'')+(h.issues.length?'<button class="secondary" data-playback-fix="inspect">Inspect '+esc(h.inspectCord||h.issues[0].cord)+'</button><button class="secondary" data-playback-fix="remove">Remove problem cords</button>':'')):'';
 box.querySelectorAll('[data-playback-fix]').forEach(b=>b.onclick=()=>{const help=S.playbackHelp;if(!help)return;if(b.dataset.playbackFix==='inspect'){inspect(help.inspectCord||help.issues[0].cord);return;}if(b.dataset.playbackFix==='auto'){const result=autoFixPlayback(S.settings,help);S.settings=result.settings;S.lastPlaybackFix=result.changes;toast('Auto-fix: '+result.changes.join(' · ')+'.');}else {const ids=new Set(help.issues.map(i=>i.cord));S.settings.tracks=S.settings.tracks.filter(t=>!ids.has(t.cord));toast('Removed '+ids.size+' problem cords. Other cords kept.');}syncControls();refresh({tracks:true,library:true});renderWhole();});}
}
function renderTimeline(){
 const p=S.plan;if(!p){const any=S.k.cords.some(eligible);$('timeline').innerHTML='<div style="padding:45px 20px;text-align:center;color:#738474">'+(S.settings.tracks.length?esc(S.playbackHelp?.why||$('planError').textContent):any?'Select measured cords below to build a loop. For twist mode, each knot also needs a recorded S/Z twist.':'This khipu has no complete playable cords. Its measurements are missing, grouped or unresolved. Source cords remain visible below and in Collection.')+'</div>';return;}
 const columns=playbackColumns(S.settings.tracks.length),width=columns.width;$('timeline').style.width=width+'px';const top=78,bottom=390,h=438,span=p.period,y=t=>top+t/span*(bottom-top);
 let svg=`<svg viewBox="0 0 ${width} ${h}" style="width:${width}px;min-width:${width}px;height:438px" role="img" aria-label="Vertical cord playback, time moves from top to bottom"><rect width="100%" height="100%" fill="#fcfcf5"/><text id="playingTime" x="12" y="20" font-size="11" fill="#60766a">${S.playing?'Playing':'Ready'} · top → bottom</text>`;
 for(let i=0;i<=6;i++){const t=span*i/6;svg+=`<line x1="52" x2="${width-18}" y1="${y(t)}" y2="${y(t)}" stroke="#e5eadc"/><text x="6" y="${y(t)+4}" fill="#788373" font-size="10">${t.toFixed(2)}s</text>`;}
 svg+=`<line x1="52" x2="${width-18}" y1="${top}" y2="${top}" stroke="#9eab90" stroke-width="5"/>`;
 p.tracks.forEach((track,i)=>{const index=S.settings.tracks.findIndex(t=>t.cord===track.cord),x=columns.x[index],color=instrumentColor(track.color),es=p.events.filter(e=>e.cord===track.cord);
 svg+=`<g class="handle" data-drag="${index}"><rect x="${x-46}" y="33" width="92" height="30" rx="6" fill="#edf1e5"/><text x="${x}" y="52" text-anchor="middle" font-size="11" fill="#385548">↕ ${esc(track.cord)}</text></g><line class="playback-cord" x1="${x}" x2="${x}" y1="${track.originTime!==undefined?y(track.originTime):top}" y2="${Math.min(bottom+12,y(es.at(-1).time)+22)}" stroke="${specimenColor(track.color)}" stroke-width="4"/><text x="${x}" y="425" text-anchor="middle" font-size="10" fill="#788373">${esc(track.color)}</text>`;
 es.forEach(e=>svg+=`<g class="knot" data-cord="${esc(track.cord)}" data-knot="${e.index}" data-time="${e.time}">${knotSymbol(S.k.cords.find(c=>c.id===track.cord).knots[e.index],x,y(e.time),S.settings.control.type==='shuffle'?'#82659b':color,true)}<title>${esc(e.raw)} · ${e.time.toFixed(3)}s${track.originCm!==undefined?' · cord origin '+track.originCm+' cm from primary cord':''}</title></g>`);
 });svg+=`<line id="playhead" class="playhead" x1="52" x2="${width-18}" y1="${top}" y2="${top}" style="display:${S.playing?'':'none'}"/></svg>`;$('timeline').innerHTML=svg;
 $('timeline').querySelectorAll('[data-knot]').forEach(e=>e.onclick=()=>inspect(e.dataset.cord,+e.dataset.knot));
 $('timeline').querySelectorAll('[data-drag]').forEach(handle=>handle.onpointerdown=ev=>{ev.preventDefault();const index=+handle.dataset.drag,initial=S.settings.tracks[index].offsetMs,start=ev.clientY,rect=$('timeline').querySelector('svg').getBoundingClientRect(),units=h/rect.height*span/(bottom-top)*1000;
  const move=e=>setOffset(index,initial+(e.clientY-start)*units),up=()=>{window.removeEventListener('pointermove',move);window.removeEventListener('pointerup',up);};window.addEventListener('pointermove',move);window.addEventListener('pointerup',up,{once:true});});
}
function renderPhysical(){
 let cords=S.settings.tracks.map(t=>S.k.cords.find(c=>c.id===t.cord)).filter(Boolean);
 const preview=!cords.length;if(preview)cords=S.k.cords.slice(0,24);
 if(!cords.length){$('selectedDiagram').textContent='This catalog record contains no cords.';return;}
 const width=Math.max(600,cords.length*120),h=260,max=Math.max(1,...cords.flatMap(c=>c.knots.map(n=>n.position_cm||0)),...cords.map(c=>c.length_cm||0)),y=v=>38+v/max*165;
 let svg=`<svg width="${width}" viewBox="0 0 ${width} ${h}" role="img" aria-label="Cord source diagram with recorded centimeter depths">`;
 for(let i=0;i<=4;i++){let value=max*i/4;svg+=`<line x1="43" x2="${width-20}" y1="${y(value)}" y2="${y(value)}" stroke="#edf0e6"/><text x="0" y="${y(value)+4}" font-size="10" fill="#788373">${value.toFixed(1)}cm</text>`;}
 cords.forEach((c,i)=>{const x=75+i*(width-100)/Math.max(1,cords.length-1),end=Math.max(c.length_cm||0,...c.knots.map(n=>n.position_cm||0));svg+=`<text x="${x}" y="18" font-size="11" text-anchor="middle" fill="#193c34">${esc(c.id)}</text><line x1="${x}" x2="${x}" y1="38" y2="${y(end)}" stroke="${specimenColor(c.color)}" stroke-width="3"/>`;
 c.knots.forEach((n,j)=>{if(n.position_cm===null)return;svg+=`<g data-cord="${esc(c.id)}" data-index="${j}">${knotSymbol(n,x,y(n.position_cm),'#69492e',true)}<title>${esc(n.raw)}</title></g>`;});svg+=`<text x="${x}" y="234" font-size="10" text-anchor="middle" fill="#738474">${esc(c.color)}</text>`;});svg+='</svg>';$('selectedDiagram').innerHTML=(preview?'<p class="small">Source preview: first '+cords.length+' cords; positioned unresolved entries play once; records without positions need measurement. Select measured cords for playback. Open Collection to see every cord.</p>':'')+svg;
 $('selectedDiagram').querySelectorAll('[data-index]').forEach(e=>{e.style.cursor='pointer';e.onclick=()=>inspect(e.dataset.cord,+e.dataset.index);});
}
function renderWhole(){
 if(!S.k)return;const k=S.k,cs=k.cords,maxExtent=Math.max(1,...cs.map(c=>c.length_cm||0),...cs.flatMap(c=>c.knots.map(n=>n.position_cm||0))),cmScale=6*(S.mapLengthScale||1),map=layoutKhipu(cs,{rowStep:maxExtent*cmScale+102,pixelsPerCm:cmScale}),lookup=new Map(map.nodes.map(n=>[n.id,n])),cords=new Map(map.nodes.map(n=>[n.id,cs[n.sourceIndex]]));S.mapLayout=map;const primaryLength=Number.isFinite(parseFloat(k.primary?.Length))?parseFloat(k.primary.Length)+' cm':'length unknown';
 const bottomOf=n=>{const c=cords.get(n.id),extent=Math.max(0,c.length_cm||0,...c.knots.map(k=>k.position_cm||0));return n.y+27+Math.max(10,extent*cmScale)+45;};
 if(S.mapObject!==k.id){S.mapObject=k.id;S.mapScale=1;}
 let svg=`<svg viewBox="0 0 ${map.width} ${map.height}" role="group" data-cm-scale="${cmScale}" aria-label="Whole khipu with recorded parent and child connections">`+colorDefs('map');
 svg+=`<line x1="25" x2="${map.width-25}" y1="38" y2="38" stroke="${cordPaint(k.primary?.Color,'map')}" stroke-width="8"/><text x="25" y="20" font-size="12" fill="#607366">Primary cord · ${esc(primaryLength)} · ${esc(k.primary?.Color||'?')} · schematic relationships</text>`;
 for(const n of map.nodes)if(!n.parent)svg+=`<line x1="${n.x}" x2="${n.x}" y1="38" y2="${n.y+26}" stroke="#a09078" stroke-width="2"/>`;

 for(const n of map.nodes){const c=cords.get(n.id),index=S.settings.tracks.findIndex(t=>t.cord===c.id),selected=index>=0,known=eligible(c)&&!n.ambiguous,paint=cordPaint(c.color,'map'),extent=Math.max(0,c.length_cm||0,...c.knots.map(n=>n.position_cm||0)),lengthKnown=Number.isFinite(c.length_cm),cordEnd=n.y+27+Math.max(lengthKnown?0:4,(lengthKnown?Math.max(0,c.length_cm):extent)*cmScale),contentEnd=n.y+27+Math.max(10,extent*cmScale);
 svg+=`<g class="cord-node ${selected?'chosen':''} ${known?'':'unavailable'}" data-cord="${esc(n.id)}" data-length-cm="${lengthKnown?c.length_cm:''}" data-cord-origin-y="${n.y+27}" role="button" tabindex="0" aria-label="${known?'Select':'Inspect unavailable'} cord ${esc(c.id)}" aria-pressed="${selected}"><rect class="cord-card" x="${n.x-34}" y="${n.y-3}" width="68" height="${contentEnd-n.y+45}" rx="9" fill="${selected?'#e2efdc':'#fffdf7'}" stroke="${selected?'#21654f':'#dddccd'}" stroke-width="${selected?3:1}"/><text x="${n.x}" y="${n.y+12}" text-anchor="middle" font-size="10" fill="#264c3b">${esc(c.id)}</text><line x1="${n.x}" x2="${n.x}" y1="${n.y+27}" y2="${cordEnd}" stroke="#b9b4a6" stroke-width="9"/><line x1="${n.x}" x2="${n.x}" y1="${n.y+27}" y2="${cordEnd}" stroke="${paint}" stroke-width="7" stroke-dasharray="${lengthKnown?'':'3 3'}"/>`;
 c.knots.forEach((knot,i)=>{if(!Number.isFinite(knot.position_cm))return;const y=n.y+27+knot.position_cm*cmScale;svg+=`<g data-source-index="${i}" data-cord="${esc(c.id)}" data-depth-cm="${knot.position_cm}" data-position-y="${y}">${knotSymbol(knot,n.x,y,'#69492e',true)}<title>${esc(knot.raw)} · depth ${knot.position_cm} cm from this cord’s top · ${esc(knot.type)} · turns/count ${esc(knot.count_or_turns)}</title></g>`;});
 svg+=`<text x="${n.x}" y="${contentEnd+17}" text-anchor="middle" font-size="9" fill="#6f7568">${esc(c.color||'?')}</text><text class="cord-length" x="${n.x}" y="${contentEnd+33}" text-anchor="middle" font-size="10" fill="#3d5849">${lengthKnown?c.length_cm+' cm':'Length ?'}</text>${selected?`<circle cx="${n.x+25}" cy="${n.y+28}" r="10" fill="#21654f"/><text x="${n.x+25}" y="${n.y+32}" text-anchor="middle" font-size="10" fill="white">${index+1}</text>`:''}<title>${esc(c.id)} · color ${esc(c.color)} · parent ${esc(c.parent)} · ${c.knots.length} records · length ${lengthKnown?c.length_cm+' cm':'unknown'}${known?'':' · unresolved, inspect only'}</title></g>`;
 }
 svg+='<defs><marker id="childArrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L8 4L0 8" fill="#49785c"/></marker></defs>';
 for(const edge of map.edges){const p=lookup.get(edge.parent),c=lookup.get(edge.child),measured=edge.attachmentDepthCm!==null,from=measured?p.y+27+edge.attachmentDepthCm*cmScale:bottomOf(p),to=c.y+27;
  svg+=`<g class="family-connection"><path class="family-link" data-parent="${esc(p.id)}" data-child="${esc(c.id)}" data-attachment-cm="${measured?edge.attachmentDepthCm:''}" d="M${p.x} ${from}C${(p.x+c.x)/2} ${from} ${(p.x+c.x)/2} ${to} ${c.x-8} ${to}" fill="none" stroke="#49785c" stroke-width="2" stroke-dasharray="4 3" marker-end="url(#childArrow)"/><text x="${(p.x+c.x)/2}" y="${(from+to)/2-8}" text-anchor="middle" font-size="9" fill="#325b42" stroke="#fffdf7" stroke-width="3" paint-order="stroke">${measured?edge.attachmentDepthCm+' cm':'child'}</text><title>${esc(p.cordId)} → ${esc(c.cordId)} · ${measured?'Recorded attachment '+edge.attachmentDepthCm+' cm from the parent cord’s top':'Parent/child relation; attachment height unrecorded or ambiguous'}</title></g>`;
 }
 svg+='</svg>';$('wholeDiagram').innerHTML=svg;applyMapZoom();
 $('wholeDiagram').querySelectorAll('.cord-node').forEach(node=>{const select=()=>{const c=cords.get(node.dataset.cord),n=lookup.get(node.dataset.cord);if($('mapFamilyMode').checked&&!n.ambiguous){selectFamily(n.id,true);return;}if(n.ambiguous){toast('Duplicate cord name at workbook row '+c.source_row+'. Inspect the original workbook before choosing a reading.');inspect(c.id);return;}if(!eligible(c)){toast('This cord has unresolved timing. Its source can be inspected but no strikes will be guessed.');inspect(c.id);return;}S.settings.cycle=0;$('cycle').value=0;toggleCord(c.id,!S.settings.tracks.some(t=>t.cord===c.id));};node.onclick=select;node.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();e.stopPropagation();select();}};});
 $('mapLengthScale').value=S.mapLengthScale||1;$('mapLengthScaleValue').textContent=(S.mapLengthScale||1)+'×';
 $('collectionKhipu').innerHTML=S.catalog.map(k=>opt(k.id,k.id+' · '+(k.alias||'No alias'))).join('');$('collectionKhipu').value=k.id;
 $('mapAttachment').textContent=S.settings.alignment==='attachment'?'✓ Recorded attachment timing':'Align playback to attachments';
 $('mapSelection').textContent=S.settings.tracks.length+' selected · '+(S.plan?S.plan.events.length+' events · '+S.plan.period.toFixed(3)+'s cycle':'choose measured cords');
 $('mapSelectedCords').innerHTML=S.settings.tracks.map((t,i)=>`<div class="map-sound-chip"><button class="secondary" data-map-remove="${esc(t.cord)}">${esc(t.cord)} ×</button>${trackSoundControls(t,i)}${trackVolumeControls(t,i)}<label class="small">Offset (ms)<input type="number" aria-label="Builder offset for ${esc(t.cord)}" data-build-offset="${i}" step="25" value="${t.offsetMs}"></label><button class="secondary" data-build-mute="${i}" aria-pressed="${!!t.muted}">${t.muted?'Unmute':'Mute'} ${esc(t.cord)}</button></div>`).join('')||'<p class="small">Click any measured cord to select it. Click again to remove it.</p>';
 $('mapSelectedCords').querySelectorAll('[data-map-remove]').forEach(b=>b.onclick=()=>toggleCord(b.dataset.mapRemove,false));bindTrackSoundControls($('mapSelectedCords'));$('mapSelectedCords').querySelectorAll('[data-build-offset]').forEach(el=>el.oninput=()=>{setOffset(+el.dataset.buildOffset,num(el.value));});$('mapSelectedCords').querySelectorAll('[data-build-mute]').forEach(el=>el.onclick=()=>{const t=S.settings.tracks[+el.dataset.buildMute];t.muted=!t.muted;refresh({tracks:true});renderWhole();});syncBuilder();
 $('knotLegend').innerHTML=[['E','Figure-eight'],['L','Long / turns'],['S','Single'],['?','Unresolved knot / group (plays at recorded depth)']].map(([type,label])=>'<span><svg viewBox="0 0 32 32">'+knotSymbol({type,eligible:type!=='?',count_or_turns:4},16,16)+'</svg>'+label+'</span>').join('');
 $('collectionTitle').textContent=`${k.id} · ${k.metadata.Aliases||'Catalog record'}`;
 $('collectionDetails').innerHTML='<div class="collection-meta">'+[['Recorded cords',cs.length],['Knot / group records',cs.reduce((n,c)=>n+c.knots.length,0)],['Cords with recorded knot positions',cs.filter(eligible).length],['Provenance',k.metadata.Provenance||'Unknown'],['Museum',k.metadata['Museum Name']||'Not recorded'],['Source recorder',k.metadata.Contributors||'Not recorded']].map(([a,b])=>`<div><small>${esc(a)}</small>${esc(b)}</div>`).join('')+'</div>';
 $('schematic').innerHTML=k.archived_schematic?`<img src="${esc(k.archived_schematic)}" alt="Archived catalog schematic for ${esc(k.id)}" style="max-width:100%">`:'<p class="small">No schematic image is archived locally for this object. The measured catalog strip above is derived from recorded data.</p>';
 $('schematic').innerHTML+=`<p><a target="_blank" rel="noopener" href="https://www.khipufieldguide.com/sketchbook/khipus/${esc(k.id)}/html/${esc(k.id)}_sketch.html">Open source schematic ↗</a></p>`;
}
function applyMapZoom(){const svg=$('wholeDiagram').querySelector('svg');if(!svg||!S.mapLayout)return;svg.style.width=S.mapLayout.width*S.mapScale+'px';svg.style.height=S.mapLayout.height*S.mapScale+'px';$('mapZoom').value=S.mapScale*100;$('mapZoomValue').textContent=Math.round(S.mapScale*100)+'%';}
function focusMapCord(id){const n=S.mapLayout?.nodes.find(n=>n.id===id);if(!n){toast('Cord not found in this khipu.');return;}S.mapScale=1;applyMapZoom();const box=$('wholeDiagram');box.scrollLeft=n.x-box.clientWidth/2;box.scrollTop=n.y+85-box.clientHeight/2;box.scrollIntoView({behavior:'smooth',block:'center'});const node=box.querySelector('.cord-node[data-cord="'+CSS.escape(id)+'"]');node?.focus({preventScroll:true});}

function inspect(id=null,index=null){
 S.inspect=id;const c=S.k?.cords.find(c=>c.id===id);$('inspectTitle').textContent=c?`${S.k.id} / ${c.id}`:`${S.k?.id} source metadata`;
 if(c){$('inspectBody').innerHTML=`<p>${esc(c.color)} · parent <b>${esc(c.parent)}</b> · source workbook row ${c.source_row} · ${eligible(c)?'Positioned cord: one sound per source entry':'One or more knot positions missing, or no knot records'}</p><div class="inline"><a href="/worktree/${esc(S.k.source)}" target="_blank">Original workbook ↗</a><button id="addFamily">Add cord + all descendants</button><button id="addParent">Add parent</button><button id="addChildren">Add children</button><button id="addNeighbors">Add catalog neighbors</button></div><p class="small">Relationships are recorded separately from starting phases. Positioned unresolved entries play once at their recorded depth. Grouped entries keep their source token and are not expanded into individual hits.</p><table class="data-table"><thead><tr><th>Event</th><th>Raw token</th><th>Depth</th><th>Twist</th><th>Status</th></tr></thead><tbody>${c.knots.map((n,i)=>`<tr class="${!n.eligible?'bad':''}" ${index===i?'style="outline:2px solid #176454"':''}><td>${i+1}</td><td>${esc(n.raw)}</td><td>${esc(n.position_cm??'unknown')}cm</td><td>${esc(n.twist)}</td><td>${n.eligible?'Located record':esc(n.reason)}</td></tr>`).join('')}</tbody></table><h3 style="margin-top:18px">Original fields</h3><pre id="rawFields"></pre><p class="small">Workbook SHA256: ${esc(S.k.source_hash)}</p>`;$('rawFields').textContent=JSON.stringify(c.raw,null,2);
  $('addFamily').onclick=()=>selectFamily(c.id,false);$('addParent').onclick=()=>addRelated([c.parent]);$('addChildren').onclick=()=>addRelated(S.k.cords.filter(n=>n.parent===c.id).map(n=>n.id));$('addNeighbors').onclick=()=>{const siblings=S.k.cords.filter(n=>n.parent===c.parent),i=siblings.findIndex(n=>n.id===c.id);addRelated([siblings[i-1]?.id,siblings[i+1]?.id].filter(Boolean));};
 }else{$('inspectBody').innerHTML='<pre id="rawFields"></pre>';$('rawFields').textContent=JSON.stringify({metadata:S.k?.metadata,primary:S.k?.primary,cord_groups_raw:S.k?.cord_groups_raw,source:S.k?.source,source_sha256:S.k?.source_hash},null,2);}
 $('inspectDialog').showModal();
}
function selectFamily(id,toggle=false){
 const family=cordFamily(S.mapLayout||layoutKhipu(S.k.cords),id),playable=family.filter(n=>eligible(S.k.cords[n.sourceIndex])),ids=new Set(playable.map(n=>n.cordId));
 if(!ids.size){toast('No complete playable cords in this family. Unresolved timing remains inspection only.');return;}
 const remove=toggle&&playable.every(n=>S.settings.tracks.some(t=>t.cord===n.cordId));let changed=0;
 if(remove){S.settings.tracks=S.settings.tracks.filter(t=>!ids.has(t.cord));changed=ids.size;}
 else for(const cord of ids)if(!S.settings.tracks.some(t=>t.cord===cord)){S.settings.tracks.push({cord,offsetMs:0,muted:false});changed++;}
 S.settings.cycle=0;$('cycle').value=0;refresh({tracks:true,library:true});renderWhole();
 const skipped=family.length-playable.length;toast(id+' family: '+changed+' cord'+(changed===1?'':'s')+(remove?' removed':' added')+' · '+ids.size+' playable'+(skipped?' · '+skipped+' without positions or empty skipped':'')+'.');
}
function addRelated(ids){let added=0,skipped=0;for(const id of ids){const c=S.k.cords.find(c=>c.id===id);if(c&&eligible(c)&&!S.settings.tracks.some(t=>t.cord===id)){S.settings.tracks.push({cord:id,offsetMs:0,muted:false});added++;}else skipped++;}refresh({tracks:true,library:true});renderWhole();toast(`${added} cord${added===1?'':'s'} added${skipped?`; ${skipped} without positions, empty or already selected`:''}.`);}
function makeAudio(){if(!S.plan)throw Error('Choose a valid arrangement first.');const key=JSON.stringify(S.settings);if(S.cache?.key===key)return S.cache;const mix=render(S.plan,S.samples);return S.cache={key,mix,plan:S.plan};}
async function startAudio(keepPhase=false){
 if(!S.plan)return;const own=++ticket;S.ctx??=new AudioContext({sampleRate:RATE});await S.ctx.resume();if(own!==ticket)return;
 if(!S.volume){S.volume=S.ctx.createGain();S.volume.connect(S.ctx.destination);}S.volume.gain.value=num($('volume').value,100)/100;
 const audio=makeAudio(),buffer=S.ctx.createBuffer(1,audio.mix.length,RATE);buffer.copyToChannel(Float32Array.from(audio.mix),0);
 const source=S.ctx.createBufferSource(),gain=S.ctx.createGain();source.buffer=buffer;source.loop=$('loop').checked;source.connect(gain).connect(S.volume);
 const now=S.ctx.currentTime+.02,old=S.source,oldGain=S.sourceGain;let phase=keepPhase&&S.playing?(now-S.anchor)%S.period:0;phase=Math.max(0,phase)%audio.plan.period;
 gain.gain.setValueAtTime(old?0:1,now);if(old){gain.gain.linearRampToValueAtTime(1,now+.03);oldGain.gain.cancelScheduledValues(now);oldGain.gain.setValueAtTime(1,now);oldGain.gain.linearRampToValueAtTime(0,now+.03);try{old.stop(now+.04);}catch{}}
 source.start(now,phase);S.source=source;S.sourceGain=gain;S.anchor=now-phase;S.period=audio.plan.period;S.playing=true;source.onended=()=>{if(S.source===source)stop();};
 $('referenceAudio').pause();document.querySelectorAll('#scoreAudio audio,#assetPreview audio').forEach(a=>a.pause());$('play').textContent='↻ Restart loop';$('playbackStatus').textContent=`Playing · ${S.plan.events.length} events · ${S.period.toFixed(3)}s${S.plan.control==='shuffle'?' · shuffled control':''}`;renderTimeline();if(!keepPhase)(S.view==='collection'?$('wholeDiagram'):$('timeline')).scrollIntoView({behavior:'smooth',block:'center'});
}
function stop(){ticket++;clearTimeout(timer);if(S.source){try{S.source.stop();S.source.disconnect();}catch{}}S.source=null;S.sourceGain=null;S.playing=false;$('play').textContent='▶ Play loop';$('playbackStatus').textContent='Ready';const p=$('playhead');if(p)p.style.display='none';document.querySelectorAll('.sounding').forEach(n=>n.classList.remove('sounding'));if($('playingTime'))$('playingTime').textContent='Ready · top → bottom';}
function tick(){
 if(S.playing&&S.ctx&&S.plan){
  const phase=Math.max(0,S.ctx.currentTime-S.anchor)%S.period,e=$('playhead'),y=78+phase/S.period*312;
  if(e){e.style.display='';e.setAttribute('y1',y);e.setAttribute('y2',y);}
  const label=$('playingTime');if(label)label.textContent=phase.toFixed(2)+'s · top → bottom';
  const active=new Set(S.plan.events.filter(e=>{if(e.gain===0)return false;const age=(phase-e.time+S.period)%S.period;return age<Math.min((e.mode==='twist'||['tone','flute','panpipe'].includes(e.instrument))?e.duration*.97:.20,S.period*.8);}).map(e=>e.cord+':'+e.index));
  document.querySelectorAll('#timeline [data-knot],#selectedDiagram [data-index],#wholeDiagram [data-source-index]').forEach(n=>n.classList.toggle('sounding',active.has(n.dataset.cord+':'+(n.dataset.knot??n.dataset.index??n.dataset.sourceIndex))));
 }
 requestAnimationFrame(tick);
}

function project(){return {schema:'khipu-studio-setup/1.0',engine:VERSION,wind_synthesis:'wind-voice/1.0',settings:structuredClone(S.settings),compiled:S.plan?structuredClone(S.plan):null,source:{khipu:S.k.id,workbook:S.k.source,workbook_sha256:S.k.source_hash,dataset_hashes:S.stats.hashes,samples_sha256:S.sampleMeta.sha256},assumptions:'Color assignments,absolute speed,phase,loop closure and optional twist magnitude and turn/count pitch mapping (1 = 220 Hz, each +1 multiplies frequency by 9/8) are playback choices. Recorded spacing is preserved unless an explicitly labeled shuffle control is selected.',notes:$('presetNote').textContent,playback_adjustments:S.lastPlaybackFix||[]};}
function saveSetupDialog(){
 $('inspectTitle').textContent='Save this arrangement';$('inspectBody').innerHTML='<p>Saved on this browser. Export JSON for a portable,source-linked copy.</p><label>Name<input id="setupName" type="text" maxlength="100" placeholder="My three-cord experiment"></label><label>Listening notes<textarea id="setupNotes" rows="3" style="width:100%"></textarea></label><button id="confirmSave" class="primary">Save arrangement</button>';
 $('inspectDialog').showModal();$('setupName').focus();$('confirmSave').onclick=()=>{const name=$('setupName').value.trim()||`${S.k.id} arrangement`;const p=project();const coded=assignSavedCodes([...S.saved,{...p,name,notes:$('setupNotes').value,savedAt:new Date().toISOString(),loop:$('loop').checked}],S.nextSavedCode);S.saved=coded.saved;S.nextSavedCode=coded.nextNumber;try{localStorage.setItem('khipuStudio:saved',JSON.stringify(S.saved));localStorage.setItem('khipuStudio:nextSavedCode',String(S.nextSavedCode));}catch(e){toast('Browser storage is full. Export JSON to keep this setup.');return;}$('inspectDialog').close();renderPresets();$('preset').value='local:'+(S.saved.length-1);$('buildPreset').value=$('preset').value;$('buildCode').value=S.saved.at(-1).code;toast('Saved as '+S.saved.at(-1).code+' · '+name+'.');};
}
async function changeView(view){
 S.view=view;document.body.classList.toggle('building',view==='collection');document.querySelectorAll('.view').forEach(e=>e.classList.toggle('active',e.id==='view-'+view));document.querySelectorAll('.nav').forEach(e=>e.classList.toggle('active',e.dataset.view===view));
 if(view==='collection')renderWhole();if(view==='scores'&&!S.corpus){S.corpus=await get('/api/corpus');renderScores();await selectScore(S.corpus.find(w=>w.work==='E188'));}
 if(view==='archive'&&!S.library){$('assetList').textContent='Indexing local research assets…';S.library=await get('/api/library');renderAssets();}
}
function renderScores(){
 $('scoreList').innerHTML=S.corpus.map(w=>`<button data-work="${w.work}"><b>${esc(w.work)}</b> ${esc(w.title)}<small>${w.inventory_url?'Complete provisional event inventory':w.passage_url?'Strict five-note passage available':'Primary plate archived · not fully transcribed'}</small></button>`).join('')+'<hr><button id="hanacScore"><b>1631</b> Hanacpachap<small>Archived CPDL score and earlier rhythm transcription</small></button>';
 $('scoreList').querySelectorAll('[data-work]').forEach(b=>b.onclick=()=>selectScore(S.corpus.find(w=>w.work===b.dataset.work)).catch(fail));$('hanacScore').onclick=()=>{$('scoreTitle').textContent='Hanacpachap cussicuinin';$('scoreStatus').textContent='CPDL1999 edition; original1631 access history is retained in the source notes.';$('scoreImage').hidden=true;$('scoreSource').href='/worktree/data/raw/music/Hanacpachap.pdf';$('scoreData').hidden=false;$('scoreData').href='/worktree/data/processed/music.json';$('scoreEventView').innerHTML='<iframe title="Hanacpachap archived score" src="/worktree/data/raw/music/Hanacpachap.pdf" style="width:100%;height:650px;border:0"></iframe>';$('scoreAudio').replaceChildren();};
}
async function selectScore(w){
 if(!w)return;document.querySelectorAll('[data-work]').forEach(b=>b.classList.toggle('active',b.dataset.work===w.work));$('scoreTitle').textContent=`${w.work} · ${w.title}`;$('scoreStatus').textContent=w.inventory_url?'Complete written-order inventory with unresolved readings; strict search exports keep exclusions separate.':w.passage_url?'Five source-supported violin notes are exported; the terminal rest duration remains unresolved.':'The original plate is archived. A complete machine-readable transcription is not yet available.';
 $('scoreSource').href=w.source_url_local;$('scoreImage').src=w.source_url_local;$('scoreImage').hidden=false;$('scoreData').hidden=!(w.inventory_url||w.passage_url);$('scoreData').href=w.inventory_url||w.passage_url||'#';$('scoreEventView').textContent='';$('scoreAudio').replaceChildren();
 const audio=w.work==='E188'?'/worktree/reports/transcription/audio/2026-12-11/full_tupamaro/full_score_once.wav':w.work==='E179a'?'/worktree/reports/transcription/audio/2026-12-11/bayle_del_chimo.wav':null;
 if(audio){$('scoreAudio').innerHTML=`<p class="small">${w.work==='E188'?'Full written-score listening scenario uses flagged edition readings; synthetic instrumental voice,not words.':'Checked five-note passage,played twice for listening.'}</p><audio controls preload="none" style="width:100%" src="${audio}"></audio>`;$('scoreAudio').querySelector('audio').onplay=stop;}
 if(w.inventory_url||w.passage_url){const d=await get(w.inventory_url||w.passage_url);const events=d.events||[];const parts=[...new Set(events.map(e=>e.part))];$('scoreEventView').innerHTML='<h3>Event coverage by part</h3>'+parts.map(p=>{const es=events.filter(e=>e.part===p);return`<p class="small"><b>${esc(p)}</b> · ${es.length} event records · ${es.filter(e=>e.kind==='rest').length} explicit rests · ${es.filter(e=>(e.strict_rhythm_eligible??e.strict_timing_eligible)===false).length} timing exclusions</p>`;}).join('')+'<p class="source-note">Pitch indices are notation conveniences. No historical frequency,tempo,lyrics or unknown durations are silently supplied.</p>';}
}
function renderAssets(){
 if(!S.library)return;const q=$('assetSearch').value.toLowerCase(),kind=$('assetKind').value;let list=S.library.filter(a=>(kind==='all'||a.kind===kind)&&`${a.name} ${a.path} ${a.root}`.toLowerCase().includes(q));
 list.sort((a,b)=>Number(b.path.includes('transcription'))-Number(a.path.includes('transcription'))||a.path.localeCompare(b.path));$('assetCount').textContent=`${list.length.toLocaleString()} assets`;
 $('assetList').innerHTML=list.slice(0,S.assetLimit).map(a=>`<button class="asset-row" data-url="${esc(a.url)}"><b>${esc(a.name)}</b><small>${esc(a.kind)} · ${(a.bytes/1024).toFixed(0)}KB · ${a.root==='archive'?'Supplementary original folder':'Working tree'}</small><small>${esc(a.path)}</small></button>`).join('')||'<p>No files match this search.</p>';
 $('moreAssets').hidden=list.length<=S.assetLimit;$('assetList').querySelectorAll('[data-url]').forEach(b=>b.onclick=()=>previewAsset(S.library.find(a=>a.url===b.dataset.url)).catch(fail));
}
async function previewAsset(a){
 const box=$('assetPreview');box.innerHTML=`<h3>${esc(a.name)}</h3><p class="small">${esc(a.root==='archive'?'Read-only supplementary source folder':'Research worktree')} · ${esc(a.path)}</p><p><a href="${esc(a.url)}" target="_blank" rel="noopener">Open original file ↗</a></p>`;
 const ext=a.name.split('.').pop().toLowerCase();if(['png','jpg','jpeg','webp','svg'].includes(ext)){const img=new Image();img.alt=a.name;img.src=a.url;box.append(img);}
 else if(ext==='wav'){const audio=document.createElement('audio');audio.controls=true;audio.src=a.url;audio.preload='none';audio.onplay=()=>{stop();$('referenceAudio').pause();};box.append(audio);}
 else if(['pdf','html'].includes(ext)){const iframe=document.createElement('iframe');iframe.title=a.name;iframe.src=a.url;iframe.setAttribute('sandbox','allow-scripts allow-same-origin');box.append(iframe);}
 else if(['json','csv','txt','md'].includes(ext)&&a.bytes<1200000){const response=await fetch(a.url),pre=document.createElement('pre');pre.textContent=(await response.text()).slice(0,80000);box.append(pre);}
 else box.insertAdjacentHTML('beforeend','<p class="small">Use the original-file link for this dataset or format. Large files are not loaded into the preview.</p>');
}
function fail(e){console.error(e);toast(e.message||String(e));$('status').textContent=e.message||String(e);$('status').classList.add('error');}
async function init(){
 try{
  const [stats,catalog,presets,meta,binary]=await Promise.all([get('/api/overview'),get('/api/catalog'),get('/api/presets'),get('/studio/assets/samples.json'),fetch('/api/drum-samples').then(r=>{if(!r.ok)throw Error('Drum sample load failed');return r.arrayBuffer();})]);
  S.mapLengthScale=Math.max(.5,Math.min(3,num(stored('khipuStudio:cordScale',1),1)));S.colorChart=await get('/studio/assets/cord_colors.json');S.stats=stats;S.catalog=catalog;S.presets=[...presets,...BUILDER_PRESETS];S.sampleMeta=meta;const values=new Float64Array(binary),n=meta.samples_per_drum;S.samples={low:values.slice(0,n),high:values.slice(n,n*2),...extraSamples()};
  S.saved=stored('khipuStudio:saved',[]);if(!Array.isArray(S.saved))S.saved=[];const coded=assignSavedCodes(S.saved,num(stored('khipuStudio:nextSavedCode',1),1));S.saved=coded.saved;S.nextSavedCode=coded.nextNumber;try{localStorage.setItem('khipuStudio:saved',JSON.stringify(S.saved));localStorage.setItem('khipuStudio:nextSavedCode',String(S.nextSavedCode));}catch{toast('Codes are available now, but browser storage could not save them. Export arrangements to keep a copy.');}renderPresets();
  $('headlineStats').innerHTML=[[stats.khipus,'KHIPUS'],[stats.cords,'CORDS'],[stats.knot_records,'KNOT / GROUP RECORDS']].map(([n,t])=>`<div><strong>${n.toLocaleString()}</strong><span>${t}</span></div>`).join('');
  const draft=stored('khipuStudio:draft',null);if(draft?.version===1){try{const x=safeSettings(draft.settings);await loadKhipu(x.khipu,{settings:x});$('presetNote').textContent='Restored your last arrangement. Your source records remain unchanged.';}catch{await loadPreset('HUM-01');}}
  else await loadPreset('HUM-01');
  $('loadPreset').onclick=()=>loadPreset($('preset').value).catch(fail);$('saveSetup').onclick=saveSetupDialog;
  $('khipuSearch').oninput=renderCatalog;$('khipu').onchange=()=>{setReference(null);$('presetNote').textContent='Select measured cords to start a new arrangement.';loadKhipu($('khipu').value).catch(fail);};$('cordSearch').oninput=renderCords;$('playableOnly').onchange=renderCords;
  $('mode').onchange=()=>{S.settings.mode=$('mode').value;refresh({tracks:true});renderWhole();};$('speed').oninput=()=>{S.settings.secondsPerCm=num($('speed').value,.45);$('speedValue').textContent=S.settings.secondsPerCm.toFixed(2);refresh();};$('cycle').oninput=()=>{S.settings.cycle=num($('cycle').value);refresh();};$('autoCycle').onclick=()=>{S.settings.cycle=0;$('cycle').value=0;refresh();};$('alignment').onchange=()=>{S.settings.alignment=$('alignment').value;refresh();};$('control').onchange=()=>{S.settings.control.type=$('control').value;refresh();};$('seed').oninput=()=>{S.settings.control.seed=num($('seed').value,42);refresh();};
  for(const id of ['planFixOrigin','buildFixOrigin','transportFixOrigin'])$(id).onclick=()=>{S.settings.alignment='origin';S.settings.cycle=0;syncControls();refresh({tracks:true});renderWhole();if(S.plan){toast('Playing every selected cord from its own top. Child attachment offsets are not used in this timing option.');startAudio(false).catch(fail);}};
  $('clearTracks').onclick=()=>{S.settings.tracks=[];refresh({tracks:true,library:true});renderWhole();};$('inspectSelected').onclick=()=>inspect(S.inspect||S.settings.tracks[0]?.cord);$('collectionSource').onclick=()=>inspect();$('chooseWhole').onclick=()=>changeView('collection');
  $('collectionKhipu').onchange=()=>{const id=$('collectionKhipu').value;loadKhipu(id,{settings:{...defaults(),khipu:id,tracks:[],cycle:0}}).catch(fail);};
  $('buildMode').onchange=()=>{S.settings.mode=$('buildMode').value;syncControls();refresh({tracks:true});renderWhole();};
  $('buildAlignment').onchange=()=>{S.settings.alignment=$('buildAlignment').value;S.settings.cycle=0;syncControls();refresh();renderWhole();};
  $('buildSpeed').oninput=()=>{const value=Number($('buildSpeed').value);if(!Number.isFinite(value)||value<.05||value>1)return;S.settings.secondsPerCm=value;S.settings.cycle=0;syncControls();refresh();};
  $('buildCodeLoad').onclick=()=>{const code=$('buildCode').value.trim().toUpperCase();if(!BUILDER_PRESETS.some(p=>p.id===code)&&!S.saved.some(p=>p.code===code)){toast('Code not found. Choose a code listed below, such as HUM-01, FAMILY-02 or SAVED-001.');return;}loadPreset(code).catch(fail);};$('buildCode').onkeydown=e=>{if(e.key==='Enter')$('buildCodeLoad').click();};$('buildCodes').querySelectorAll('[data-builder-code]').forEach(b=>b.onclick=()=>loadPreset(b.dataset.builderCode).catch(fail));
  $('buildSave').onclick=saveSetupDialog;$('buildStop').onclick=stop;$('buildLoad').onclick=()=>{const id=$('buildPreset').value;if(id!=='draft')loadPreset(id).then(()=>{$('buildPreset').value=id;}).catch(fail);};
  $('mapClear').onclick=()=>{S.settings.tracks=[];refresh({tracks:true,library:true});renderWhole();};
  $('mapCountPitch').onclick=()=>{S.settings.mode='count';S.settings.control.type='original';S.settings.cycle=0;for(const t of S.settings.tracks){t.model='inherit';t.instrument='color';}syncControls();refresh({tracks:true});renderWhole();toast(S.plan?'Turn/count now selects pitch; spacing and color instruments are retained.':'A selected cord is missing a usable count. See Compose for details.');};
  $('mapAttachment').onclick=()=>{S.settings.alignment='attachment';$('alignment').value='attachment';S.settings.cycle=0;$('cycle').value=0;refresh();renderWhole();toast(S.plan?'Playback now follows recorded parent attachment depths.':'Exact playback needs recorded attachment depths for every selected child. See Compose for details.');};
  $('mapPlay').onclick=()=>startAudio(false).catch(fail);$('mapZoom').oninput=()=>{S.mapScale=num($('mapZoom').value,100)/100;applyMapZoom();};
  $('mapLengthScale').oninput=()=>{S.mapLengthScale=num($('mapLengthScale').value,1);try{localStorage.setItem('khipuStudio:cordScale',JSON.stringify(S.mapLengthScale));}catch{}renderWhole();};
  $('mapFit').onclick=()=>{S.mapScale=Math.min(1,($('wholeDiagram').clientWidth-12)/S.mapLayout.width);applyMapZoom();};
  $('mapFocus').onclick=()=>focusMapCord(S.settings.tracks[0]?.cord||S.k.cords[0]?.id);$('mapFindButton').onclick=()=>focusMapCord($('mapFind').value.trim());$('closeInspect').onclick=()=>$('inspectDialog').close();
  document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>changeView(b.dataset.view).catch(fail));$('play').onclick=()=>startAudio(false).catch(fail);$('stop').onclick=stop;$('loop').onchange=()=>{if(S.source)S.source.loop=$('loop').checked;};$('volume').oninput=()=>{if(S.volume)S.volume.gain.value=num($('volume').value,100)/100;};$('referenceAudio').onplay=stop;
  $('exportWav').onclick=()=>{try{const a=makeAudio();download(new Blob([wav(a.mix)],{type:'audio/wav'}),`${S.k.id}_${S.plan.mode}_${S.settings.control.type}_cycle.wav`);toast('One complete cycle exported. Setup JSON preserves the source values and interpretation.');}catch(e){fail(e);}};
  $('exportSetup').onclick=()=>download(new Blob([JSON.stringify(project(),null,2)],{type:'application/json'}),`${S.k.id}_studio_setup.json`);
  $('importSetup').onchange=async()=>{try{const file=$('importSetup').files[0];if(!file)return;if(file.size>2000000)throw Error('Setup files must be smaller than2MB.');const p=JSON.parse(await file.text());if(p.schema!=='khipu-studio-setup/1.0')throw Error('Unrecognized setup schema.');const x=safeSettings(p.settings);await loadKhipu(x.khipu,{settings:x});$('presetNote').textContent=p.notes||'Imported arrangement.';setReference(null);if(p.source?.dataset_hashes?.khipus!==S.stats.hashes.khipus)toast('This setup references a different data snapshot. Check the source records before comparing results.');else toast('Setup imported.');}catch(e){fail(e);}finally{$('importSetup').value='';}};
  $('assetSearch').oninput=()=>{S.assetLimit=70;renderAssets();};$('assetKind').onchange=()=>{S.assetLimit=70;renderAssets();};$('moreAssets').onclick=()=>{S.assetLimit+=100;renderAssets();};
  window.addEventListener('keydown',e=>{if(e.code==='Space'&&!['INPUT','TEXTAREA','SELECT','BUTTON'].includes(document.activeElement.tagName)&&!$('inspectDialog').open){e.preventDefault();if(S.playing)stop();else startAudio(false).catch(fail);}});
  await changeView('collection');tick();window.KhipuStudio={state:S,compile,render,wav,project,loadPreset,loadKhipu,stop,startAudio,makeAudio,changeView};
 }catch(e){fail(e);$('status').textContent='Unable to load the studio: '+e.message;}
}
init();
