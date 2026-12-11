"""Three measured cords x two five-level phase grids, using saved drum recipe v1."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,wave,csv,html
import numpy as np
import render_color_drums_KH0517 as sound
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent/'2026-12-11/KH0517_three_cord_offsets_v1'
IDS=['p181s1','p181s1s1','p182s1'];GRID=[F(-9,20),F(-9,40),F(0),F(9,40),F(9,20)];SCALE=F(9,20)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2),encoding='utf8',newline='\n')
def save(name,pcm):
    assert pcm.dtype==np.dtype('<i2') and np.max(np.abs(pcm.astype(np.int32)))<32767
    p=OUT/name
    with wave.open(str(p),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sound.SR);w.writeframes(pcm.tobytes())
    with wave.open(str(p),'rb') as w:assert w.getnframes()==len(pcm) and w.getnchannels()==1 and w.getframerate()==sound.SR
    return dict(path=p.relative_to(ROOT).as_posix(),filename=name,sha256=sha(p),seconds=len(pcm)/sound.SR,
        peak=float(np.max(np.abs(pcm.astype(np.int32))))/32767)
def tag(v):return ('minus' if v<0 else 'plus' if v>0 else 'zero')+str(round(abs(float(v))*1000)).zfill(3)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    kp=ROOT/'data/processed/khipus.json';sp=ROOT/'data/processed/sequences.json';rp=ROOT/'reports/transcription/audio/recipes/color_drums_v1/recipe.json'
    recipe=json.loads(rp.read_text());renderer=Path(sound.__file__)
    assert hashlib.sha256(renderer.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==recipe['renderer_lf_canonical_sha256']
    k=next(k for k in json.loads(kp.read_text()) if k['id']=='KH0517');cords={c['id']:c for c in k['cords']};seq=json.loads(sp.read_text())
    assert cords[IDS[1]]['parent']==IDS[0]
    roots=[c['id'] for c in k['cords'] if c['parent']=='primary']
    assert roots.index(cords[IDS[2]]['parent'])==roots.index(cords[IDS[0]]['parent'])+1
    tracks=[];samples={color:sound.drum(color) for color in ['AB','W:AB']}
    for cid in IDS:
        c=cords[cid];s=next(s for s in seq if s['khipu']==k['id'] and s['cord']==cid and s['kind']=='individual_knot')
        assert len(c['knots'])==4 and s['tokens']==[n['raw'] for n in c['knots']]
        assert all(n['eligible'] and n['type'] in ['E','L','S'] for n in c['knots']) and c['color'] in samples
        positions=[F(str(n['position_cm'])) for n in c['knots']]
        assert positions==[F(str(p)) for p in s['coordinates']] and all(b>a for a,b in zip(positions,positions[1:]))
        onsets=[(p-positions[0])*SCALE for p in positions]
        tracks.append(dict(cord=cid,parent=c['parent'],color=c['color'],source_row=c['source_row'],sequence_id=s['id'],source_event_ids=s['event_ids'],
            raw_tokens=s['tokens'],positions_cm=list(map(str,positions)),relative_onsets_seconds=list(map(str,onsets)),notes=c['raw']['Notes']))
    assert tracks[0]['relative_onsets_seconds']==tracks[2]['relative_onsets_seconds']
    # Preserve the prior parent/child period; decay crossing its end wraps naturally.
    baseline_path=ROOT/'reports/transcription/audio/2026-12-11/cord_pair_offsets_v1/variants.json'
    baseline_records=json.loads(baseline_path.read_text())
    baseline=next(r for r in baseline_records if r['variant_id']=='family_181_zero000ms')
    cycle=F(baseline['cycle_seconds']);nframes=baseline['cycle_frames'];baseline_checks=[]
    assert nframes==round(float(cycle)*sound.SR)
    records=[];rows=[];timelines=[];buffers={}
    for b in GRID:
        reel=[];rowids=[];cursor=0
        for c in GRID:
            vid='B_'+tag(b)+'_C_'+tag(c);offsets=[F(0),b,c];shift=-min(offsets);mix=np.zeros(nframes);events=[]
            for track_index,(track,offset) in enumerate(zip(tracks,offsets)):
                original=list(map(F,track['relative_onsets_seconds']));positions=list(map(F,track['positions_cm']));actual=[]
                for i,onset in enumerate(original):
                    when=F(1,10)+shift+offset+onset;start=round(float(when)*sound.SR);sample=samples[track['color']]
                    assert 0<=start<nframes and abs(start/sound.SR-float(when))<=.500001/sound.SR
                    remaining=nframes-start
                    mix[start:start+min(len(sample),remaining)]+=sample[:remaining]
                    if len(sample)>remaining:mix[:len(sample)-remaining]+=sample[remaining:]
                    actual.append(when)
                    events.append(dict(cord=track['cord'],color=track['color'],raw_token=track['raw_tokens'][i],source_event_id=track['source_event_ids'][i],
                        position_cm=track['positions_cm'][i],onset_seconds=str(when),onset_frame=start,velocity=1))
                if track_index==1 and c==0:
                    prior=next(r for r in baseline_records if r['variant_id']=='family_181_'+tag(b)+'ms')
                    with wave.open(str(ROOT/prior['audio']['path']),'rb') as w:expected=w.readframes(w.getnframes())
                    assert np.rint(sound.master(mix)*32767).astype('<i2').tobytes()==expected
                    baseline_checks.append(prior['variant_id'])
                assert [y-x for x,y in zip(actual,actual[1:])]==[y-x for x,y in zip(original,original[1:])]
                assert all((y-x)/(p2-p1)==SCALE for x,y,p1,p2 in zip(actual,actual[1:],positions,positions[1:]))
            assert F(events[4]['onset_seconds'])-F(events[0]['onset_seconds'])==b
            assert F(events[8]['onset_seconds'])-F(events[0]['onset_seconds'])==c
            pcm=np.rint(sound.master(mix)*32767).astype('<i2');audio=save(vid+'.wav',pcm);buffers[vid]=pcm;rowids.append(vid)
            records.append(dict(variant_id=vid,cord_a=IDS[0],cord_b=IDS[1],cord_c=IDS[2],b_offset_ms=round(float(b)*1000),c_offset_ms=round(float(c)*1000),
                b_offset_seconds=str(b),c_offset_seconds=str(c),common_shift_seconds=str(shift),cycle_seconds=str(cycle),cycle_frames=nframes,
                event_count=len(events),events=events,audio=audio,listener_rating='not yet rated',interpretation='Exploratory phase setting,not measured synchronization.'))
            start=cursor
            for _ in range(3):reel.append(pcm);cursor+=len(pcm)
            timelines.append(dict(variant_id=vid,b_offset_ms=round(float(b)*1000),c_offset_ms=round(float(c)*1000),start_seconds=start/sound.SR,end_seconds=cursor/sound.SR,repeats=3))
            if c!=GRID[-1]:
                pause=np.zeros(round(.65*sound.SR),dtype='<i2');reel.append(pause);cursor+=len(pause)
        out=save('child_'+tag(b)+'_third_cord_offset_sweep.wav',np.concatenate(reel))
        rows.append(dict(b_offset_ms=round(float(b)*1000),variant_ids=rowids,demo=out))
    assert len(records)==25 and all(r['event_count']==12 for r in records) and len(baseline_checks)==5
    dump(OUT/'variants.json',records);dump(OUT/'sweep_timelines.json',timelines)
    fields=['variant_id','b_offset_ms','c_offset_ms','event_count','listener_rating','notes']
    with (OUT/'listening_log.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(records)
    previous=ROOT/'reports/transcription/audio/2026-12-11/cord_pair_offsets_v1/family_181_offset_sweep.wav'
    dump(OUT/'user_observation.json',dict(user_report='The 1st one seems to be a song',interpreted_reference='First embedded audio in previous response:KH0517 parent/child offset preview',
        audio_path=previous.relative_to(ROOT).as_posix(),audio_sha256=sha(previous),specific_offset_identified=False,
        qualification='Reference interpreted from message order; no individual offset preference or historical musical intent inferred.'))
    dump(OUT/'manifest.json',dict(schema='khipu-three-cord-offset-audition/1.0',khipu='KH0517',recipe_id='color_drums_v1',cords=tracks,conditions=25,
        offsets_ms=[round(float(v)*1000) for v in GRID],fixed_reference_cord=IDS[0],color_drums=recipe['color_drums'],seconds_per_cm=str(SCALE),
        cycle_seconds=str(cycle),cycle_frames=nframes,previews=rows,
        relationships=dict(parent_child=[IDS[0],IDS[1]],third='p182s1 is a subsidiary of the next primary pendant after p181;not a direct sibling/child of p181s1.',
            identical_spacing='A and C share the same gap pattern;different C offsets test its interlocking repeat rather than a new melodic line.'),
        held_fixed='Raw knot events,within-cord intervals,drum samples,color mapping,velocity,timing scale and recipe mastering. No song inputs,beat snapping,turn-count accents or fills.',
        playback_assumptions='A at0,B/C exploratory phase offsets;shared positive shift when needed. Prior parent/child loop period preserved for all25 variants. Drum decay tails wrap across the seam without adding a strike;closing gap not inferred from knots.',
        prior_pair_baselines_reproduced=baseline_checks,
        loops='Player repeats single-cycle WAVs until paused. Each row preview repeats each C offset three times,with0.65second condition separators.',
        controls='All25 cases retained;no random/shuffle controls or significance claim. User impression recorded separately,not promoted to a result.',
        inputs=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in [kp,sp,ROOT/k['source'],rp,renderer,baseline_path]]))
    for row in rows:
        with wave.open(str(ROOT/row['demo']['path']),'rb') as w:reel=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
        cursor=0
        for i,vid in enumerate(row['variant_ids']):
            block=buffers[vid]
            for _ in range(3):assert np.array_equal(reel[cursor:cursor+len(block)],block);cursor+=len(block)
            if i<4:cursor+=round(.65*sound.SR)
        assert cursor==len(reel)
    dump(OUT/'validation.json',dict(status='passed',conditions=25,knots_per_cycle=12,relationship_checks=True,raw_token_and_coordinate_checks=True,
        within_cord_fraction_intervals_unchanged=True,both_relative_offsets_exact=True,sample_rounding_max_half_frame=True,
        same_recipe_renderer_hash=True,all_five_prior_pair_baselines_pcm_identical=True,fixed_cycle_frames=nframes,preview_repeats_pcm_identical=True,clipped_samples=0))
    lookup={r['variant_id']:dict(file=r['audio']['filename'],b=r['b_offset_ms'],c=r['c_offset_ms']) for r in records}
    table=[]
    for row in rows:
        buttons=''.join(f'<td><button data-id="{vid}" aria-label="B {lookup[vid]["b"]:+d} ms,C {lookup[vid]["c"]:+d} ms">{lookup[vid]["c"]:+d}</button></td>' for vid in row['variant_ids'])
        table.append(f'<tr><th>{row["b_offset_ms"]:+d} ms</th>{buttons}</tr>')
    links=''.join(f'<li><a href="{row["demo"]["filename"]}">B {row["b_offset_ms"]:+d} ms:preview all five C offsets</a></li>' for row in rows)
    doc='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>KH0517 three-cord loops</title>
<style>body{font:17px/1.5 system-ui;max-width:950px;margin:24px auto;padding:0 18px;background:#f7f6ef;color:#193d37}.sticky{position:sticky;top:0;background:#f7f6ef;padding:12px 0}audio{width:100%}table{border-collapse:collapse;background:white}td,th{padding:9px;border:1px solid #bfd0c7}button{padding:12px 18px;min-width:75px;background:white;border:1px solid #347b6d;border-radius:5px;font-size:17px;color:#193d37;cursor:pointer}button.active{background:#176653;color:white}.scroll{overflow:auto}</style>
<h1>KH0517:three-cord drum loops</h1><p>A:p181s1 (higher drum). B:p181s1s1 (low drum,parent/child with A). C:p182s1 (higher drum,neighboring pendant branch).</p>
<p>Each button loops one version until paused. Rows:B offset;columns:C offset,relative to A. Negative starts earlier;positive later. Same sounds and measured knot spacing throughout.</p>
<div class="sticky"><strong id="status">Choose an offset combination</strong><audio id="audio" controls loop preload="none"></audio></div><div class="scroll"><table><thead><tr><th>B offset / C offset</th>'''+''.join(f'<th>{round(float(v)*1000):+d} ms</th>' for v in GRID)+'''</tr></thead><tbody>'''+''.join(table)+'''</tbody></table></div>
<h2>Preview recordings</h2><p>Each preview holds B fixed and plays C at−450,−225,0,+225,+450ms,three cycles each.</p><ul>'''+links+'''</ul>
<p>12 knots;one strike per knot.0.45seconds/cm. Actual synchronization and loop boundary remain unknown. No version has been rated or identified as a historical song.</p>
<p><a href="variants.json">Source events and exact settings</a> · <a href="listening_log.csv">Listening log</a></p><script>const data='''+json.dumps(lookup)+''';const player=document.getElementById('audio');document.querySelectorAll('button[data-id]').forEach(button=>button.addEventListener('click',async()=>{const item=data[button.dataset.id];player.pause();player.src=item.file;player.loop=true;document.querySelectorAll('button').forEach(b=>b.classList.remove('active'));button.classList.add('active');document.getElementById('status').textContent='B '+item.b+'ms,C '+item.c+'ms';try{await player.play()}catch(e){document.getElementById('status').textContent+=' — press Play';}}));</script></html>'''
    (OUT/'player.html').write_text(doc,encoding='utf8',newline='\n')
    assert all((OUT/r['audio']['filename']).is_file() for r in records)
    print(json.dumps(dict(conditions=25,cords=IDS,cycle_seconds=float(cycle),previews=rows),indent=2))
if __name__=='__main__':main()
