"""Preserve the user's preferred KH0517 preview group;apply its settings to KH0442."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,wave,csv
import numpy as np
import render_color_drums_KH0517 as sound
ROOT=Path(__file__).resolve().parents[3];AUDIO=Path(__file__).resolve().parent
OLD=AUDIO/'2026-12-11/KH0517_three_cord_offsets_v1';SAVED=AUDIO/'saved_setups/KH0517_preferred_trio_v1';OUT=AUDIO/'2026-12-11/KH0442_three_cords_v1'
IDS=['p13','p13s3','p21'];SCALE=F(9,20);OFFSETS=[F(-9,20),F(-9,40),F(0),F(9,40),F(9,20)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2),encoding='utf8',newline='\n')
def tag(v):return ('minus' if v<0 else 'plus' if v>0 else 'zero')+str(round(abs(float(v))*1000)).zfill(3)
def save(name,pcm):
    assert pcm.dtype==np.dtype('<i2') and np.max(np.abs(pcm.astype(np.int32)))<32767
    p=OUT/name
    with wave.open(str(p),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sound.SR);w.writeframes(pcm.tobytes())
    with wave.open(str(p),'rb') as w:assert w.getnframes()==len(pcm) and w.getframerate()==sound.SR and w.getnchannels()==1
    return dict(path=p.relative_to(ROOT).as_posix(),filename=name,sha256=sha(p),seconds=len(pcm)/sound.SR,peak=float(np.max(np.abs(pcm.astype(np.int32))))/32767)
def main():
    SAVED.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
    prior=json.loads((OLD/'manifest.json').read_text());oldvariants=json.loads((OLD/'variants.json').read_text())
    preview=next(p for p in prior['previews'] if p['b_offset_ms']==0)
    selected=[r for r in oldvariants if r['b_offset_ms']==0];assert len(selected)==5
    source=ROOT/preview['demo']['path'];assert sha(source)==preview['demo']['sha256']
    favorite=SAVED/'preferred_preview.wav';favorite.write_bytes(source.read_bytes());assert sha(favorite)==sha(source)
    saved=dict(setup_id='KH0517_preferred_trio_v1',source_generation_commit='c9adb02',user_selection='The first one',
        interpreted_reference='First embedded preview in the prior three-cord response: B=0,third-cord offset sweep.',specific_c_offset_selected=False,
        cords=prior['cords'],b_offset_ms=0,c_offsets_ms=[r['c_offset_ms'] for r in selected],cycle_seconds=prior['cycle_seconds'],cycle_frames=prior['cycle_frames'],
        recipe_id=prior['recipe_id'],color_drums=prior['color_drums'],seconds_per_cm=prior['seconds_per_cm'],
        preview=dict(path=favorite.relative_to(ROOT).as_posix(),sha256=sha(favorite),source_path=source.relative_to(ROOT).as_posix(),source_sha256=sha(source)),
        selected_variants=selected,source_manifest_path=(OLD/'manifest.json').relative_to(ROOT).as_posix(),source_manifest_sha256=sha(OLD/'manifest.json'),
        source_inputs=prior['inputs'],listening_observation='User said three cords felt like they fit,then selected the first preview. Preference saved at preview-group level;no exact third-cord offset inferred.',
        scientific_status='Subjective preferred listening configuration,not established song identification or a statistical result.')
    dump(SAVED/'setup.json',saved)
    renderer=Path(sound.__file__);recipepath=AUDIO/'recipes/color_drums_v1/recipe.json';recipe=json.loads(recipepath.read_text())
    assert hashlib.sha256(renderer.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==recipe['renderer_lf_canonical_sha256']
    kp=ROOT/'data/processed/khipus.json';sp=ROOT/'data/processed/sequences.json';k=next(k for k in json.loads(kp.read_text()) if k['id']=='KH0442')
    cords={c['id']:c for c in k['cords']};seq=json.loads(sp.read_text());tracks=[];samples={c:sound.drum(c) for c in ['AB','W:AB']}
    assert cords[IDS[1]]['parent']==IDS[0] and cords[IDS[2]]['parent']=='primary'
    for cid in IDS:
        c=cords[cid];s=next(s for s in seq if s['khipu']==k['id'] and s['cord']==cid and s['kind']=='individual_knot')
        assert len(c['knots'])==2 and all(n['eligible'] and n['type'] in ['E','L','S'] for n in c['knots'])
        assert s['tokens']==[n['raw'] for n in c['knots']]
        positions=[F(str(n['position_cm'])) for n in c['knots']];assert positions==[F(str(p)) for p in s['coordinates']]
        assert all(b>a for a,b in zip(positions,positions[1:]))
        tracks.append(dict(cord=cid,parent=c['parent'],color=c['color'],source_row=c['source_row'],source_event_ids=s['event_ids'],raw_tokens=s['tokens'],
            positions_cm=list(map(str,positions)),relative_onsets_seconds=[str((p-positions[0])*SCALE) for p in positions],notes=c['raw']['Notes']))
    assert [t['color'] for t in tracks]==[t['color'] for t in prior['cords']]==['W:AB','AB','W:AB']
    nframes=prior['cycle_frames'];cycle=F(prior['cycle_seconds']);records=[];reel=[];timelines=[];cursor=0
    for offset in OFFSETS:
        offsets=[F(0),F(0),offset];shift=-min(offsets);mix=np.zeros(nframes);events=[]
        for track,delta in zip(tracks,offsets):
            relative=list(map(F,track['relative_onsets_seconds']));actual=[]
            for i,t in enumerate(relative):
                when=F(1,10)+shift+delta+t;start=round(float(when)*sound.SR);sample=samples[track['color']]
                assert 0<=start<nframes and abs(start/sound.SR-float(when))<=.500001/sound.SR
                remaining=nframes-start;mix[start:start+min(remaining,len(sample))]+=sample[:remaining]
                if len(sample)>remaining:mix[:len(sample)-remaining]+=sample[remaining:]
                actual.append(when);events.append(dict(cord=track['cord'],color=track['color'],raw_token=track['raw_tokens'][i],source_event_id=track['source_event_ids'][i],
                    position_cm=track['positions_cm'][i],onset_seconds=str(when),onset_frame=start,velocity=1))
            assert [b-a for a,b in zip(actual,actual[1:])]==[b-a for a,b in zip(relative,relative[1:])]
        assert len(events)==6 and F(events[2]['onset_seconds'])==F(events[0]['onset_seconds'])
        assert F(events[4]['onset_seconds'])-F(events[0]['onset_seconds'])==offset
        pcm=np.rint(sound.master(mix)*32767).astype('<i2');audio=save('third_'+tag(offset)+'.wav',pcm)
        records.append(dict(variant_id='KH0442_C_'+tag(offset),b_offset_ms=0,c_offset_ms=round(float(offset)*1000),cycle_seconds=str(cycle),cycle_frames=nframes,
            event_count=6,events=events,audio=audio,listener_rating='not yet rated'))
        start=cursor
        for _ in range(3):reel.append(pcm);cursor+=len(pcm)
        timelines.append(dict(c_offset_ms=round(float(offset)*1000),start_seconds=start/sound.SR,end_seconds=cursor/sound.SR,repeats=3))
        if offset!=OFFSETS[-1]:pause=np.zeros(round(.65*sound.SR),dtype='<i2');reel.append(pause);cursor+=len(pause)
    sweep=save('KH0442_first_pair_together_third_cord_sweep.wav',np.concatenate(reel))
    # Preserve exact interval and waveform repeat checks without modifying previous recordings.
    with wave.open(str(ROOT/sweep['path']),'rb') as w:combined=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
    index=0
    for i,record in enumerate(records):
        with wave.open(str(ROOT/record['audio']['path']),'rb') as w:block=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
        for _ in range(3):assert np.array_equal(combined[index:index+len(block)],block);index+=len(block)
        if i<4:index+=round(.65*sound.SR)
    assert index==len(combined)
    dump(OUT/'variants.json',records);dump(OUT/'sweep_timeline.json',timelines)
    dump(OUT/'manifest.json',dict(schema='khipu-preferred-trio-transfer/1.0',khipu='KH0442',alias=k['metadata']['Aliases'],cords=tracks,
        parent_child=[IDS[0],IDS[1]],third_relationship='p21 is another primary pendant;not asserted to be adjacent to p13.',
        choice='New previously unauditioned khipu trio with complete measured parent/child pair,same color roles,and a third higher-color cord. No listening/song-fit ranking.',
        reference_setup=(SAVED/'setup.json').relative_to(ROOT).as_posix(),reference_setup_sha256=sha(SAVED/'setup.json'),
        settings_preserved=dict(recipe_id='color_drums_v1',color_roles=['W:AB','AB','W:AB'],seconds_per_cm=str(SCALE),cycle_seconds=str(cycle),cycle_frames=nframes,
            b_offset_ms=0,c_offsets_ms=[round(float(o)*1000) for o in OFFSETS],loop_repeats_per_preview_condition=3,condition_separator_seconds='.65'),
        differences='Only selected source cords/khipu changed;6 knots rather than12. Source events were not padded,duplicated,stretched or interpolated to match reference density.',
        preview=sweep,inputs=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in [kp,sp,ROOT/k['source'],recipepath,renderer]],
        uncertainty='Color drum assignments,synchronization and loop closure remain audition assumptions. User preferred the whole earlier preview;no C offset individually selected.',
        validation='Original preferred preview copied byte-exact;all6 raw records/coordinates/colors checked;within-cord intervals and relative offsets unchanged;exact reference frame period;nonclipping WAVs and identical preview repetitions checked.'))
    dump(OUT/'validation.json',dict(status='passed',preferred_preview_byte_identical=True,conditions=5,knots_per_cycle=6,color_roles_match_reference=True,
        seconds_per_cm_unchanged=True,cycle_frames_equal_reference=True,raw_source_records_checked=True,preview_blocks_pcm_identical=True,clipped_samples=0))
    fields=['variant_id','b_offset_ms','c_offset_ms','event_count','listener_rating','notes']
    with (OUT/'listening_log.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(records)
    buttons=''.join(f'<button data-file="{r["audio"]["filename"]}" data-label="Third cord {r["c_offset_ms"]:+d}ms">{r["c_offset_ms"]:+d}ms</button>' for r in records)
    (OUT/'player.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>KH0442 three-cord loops</title>
<style>body{font:18px/1.5 system-ui;max-width:820px;margin:30px auto;padding:0 18px;background:#f7f6ef;color:#163e34}button{font:inherit;padding:12px;margin:5px;border:1px solid #367966;background:white;border-radius:6px;cursor:pointer}.active{background:#176653;color:white}audio{display:block;width:100%;margin:18px 0}</style>
<h1>KH0442:three-cord comparison</h1><p>A:p13 higher drum;B:p13s3 low drum;C:p21 higher drum. A/B begin together. Choose C's offset to loop until paused.</p>
<strong id="status">Choose a third-cord offset</strong><audio id="player" controls loop preload="none"></audio><div>'''+buttons+'''
</div><p>Same saved drum sounds,0.45seconds/cm and3.475second loop period as preferred KH0517 preview. Six knots,not twelve;none added to fill gaps.</p>
<p><a href="KH0442_first_pair_together_third_cord_sweep.wav">Preview all five offsets,three repeats each</a> · <a href="manifest.json">Exact source/settings</a></p>
<script>const p=document.getElementById('player');document.querySelectorAll('button').forEach(b=>b.addEventListener('click',async()=>{p.pause();p.src=b.dataset.file;p.loop=true;document.getElementById('status').textContent=b.dataset.label;document.querySelectorAll('button').forEach(x=>x.classList.remove('active'));b.classList.add('active');try{await p.play()}catch(e){document.getElementById('status').textContent+=' — press Play';}}));</script></html>''',encoding='utf8',newline='\n')
    print(json.dumps(dict(saved_preferred=sha(favorite),new_khipu='KH0442',cords=IDS,events_per_cycle=6,conditions=5,preview=sweep),indent=2))
if __name__=='__main__':main()
