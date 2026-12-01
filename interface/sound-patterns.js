'use strict';
const $=id=>document.getElementById(id);let manifest,active;
async function get(url){const r=await fetch(url);if(!r.ok)throw Error(`${url}: ${r.status}`);return r.json()}
function clip(id,path){$(id).src='../'+path}
function update(){document.querySelectorAll('audio').forEach(a=>a.pause());active=manifest.cases[Number($('case').value)];const c=active.choice;
 $('title').textContent=`${active.khipu} (${active.alias}) / ${active.cord} · ${c.song}, ${c.voice}`;
 let mapping=c.twist_mapping?`Global tactile mapping: S → ${['down','repeat','up'][c.twist_mapping.S+1]}, Z → ${['down','repeat','up'][c.twist_mapping.Z+1]}.`:`${c.transform} spacing/feature transform; ${c.correlation<0?'larger feature → lower/shorter sound':'larger feature → higher/longer sound'}.`;
 $('description').textContent=`${active.audio_rules}. ${mapping}`;
 $('evidence').textContent=`${active.note_count} musical events from ${active.physical_knot_count} recorded knots; historical measures ${c.measure_start}–${c.measure_end}. ${c.score_kind==='absolute_correlation'?'Correlation':'Pitch-direction agreement'}: ${c.score.toFixed(3)}. Source: ${active.source}, row ${active.source_row}.`;
 $('statistics').textContent=`Adjusted conservative p = ${active.p_bonferroni.toFixed(3)} · no supported musical decoding`;
 clip('montage',active.files.compare_khipu_then_score_then_shuffle.wav);clip('khipu',active.files.khipu_isolated.wav);clip('reference',active.files.historical_isolated.wav);clip('historical',active.files.historical_combined.wav);setHold();
 $('sectionTimes').textContent=active.montage_sections.map(s=>`${s.source.replaceAll('_',' ')} starts at ${s.start_seconds.toFixed(1)}s`).join(' · ');
 $('pitchWarning').textContent=active.reference_pitches_known?'The historical combined clip uses transcribed pitches, timing and holds, with a global transposition only.':'This passage’s historical pitches are not yet transcribed. Its reference clip uses one pitch to demonstrate its written timing and holds; it is not a reconstructed melody.';
 $('coords').textContent=`Physical coordinates (cm): ${active.physical_coordinates_cm.join(', ')}. Reading: ${c.reverse?'reverse/up':'forward/down'}.`;
 $('events').replaceChildren();c.feature_values.forEach((value,i)=>{const row=document.createElement('tr');[i+1,value,c.target_values[i]].forEach(v=>{const td=document.createElement('td');td.textContent=typeof v==='number'?Number(v.toFixed(5)):v;row.append(td)});$('events').append(row)});
 $('chart').src='../'+active.chart;$('record').textContent=JSON.stringify(active,null,2)}
function setHold(){if(active)clip('combined',active.files[$('holds').value==='type'?'khipu_combined_type_holds':'khipu_combined_gap_holds'].wav)}
async function init(){try{const results=await Promise.all([get('../audio/sound_patterns/manifest.json'),get('../reports/sound_patterns/summary.json')]);manifest=results[0];const summary=results[1];
 manifest.cases.forEach((c,i)=>{const o=document.createElement('option');o.value=i;o.textContent=`${c.khipu} / ${c.cord} — ${c.choice.rule.replaceAll('_',' ')}`;$('case').append(o)});
 $('status').textContent='Experimental sonification, not authentic reconstructed Inca music. These are candidate similarities; none passed the stronger statistical screen.';
 $('summary').textContent=`${summary.tests} new cord/length tests searched six sound hypotheses. Correction accounts for ${summary.family_tests} old and new comparisons. ${summary.significant} passed. Exact tests enumerate manageable order spaces; larger spaces use conservative futility bounds for a predeclared 65,535-draw test.`;
 clip('verses',manifest.verse_demo.wav);$('verseRecord').textContent=JSON.stringify(manifest.verse_demo,null,2);$('case').onchange=update;$('holds').onchange=setHold;update();
 document.querySelectorAll('audio').forEach(a=>a.addEventListener('play',()=>document.querySelectorAll('audio').forEach(b=>{if(a!==b)b.pause()})));
 }catch(e){$('status').textContent='Unable to load comparisons: '+e.message;console.error(e)}}init();
