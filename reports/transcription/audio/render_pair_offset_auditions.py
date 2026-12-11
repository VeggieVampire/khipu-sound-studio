"""Predeclared structural pairs x offsets; preserve color drums and intra-cord timing."""
from pathlib import Path
from fractions import Fraction as F
import json,csv,hashlib,wave,html
import numpy as np
import render_color_drums_KH0517 as sound
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent/'2026-12-11/cord_pair_offsets_v1'
SCALE=F(9,20);OFFSETS=[F(-9,20),F(-9,40),F(0),F(9,40),F(9,20)]
PAIRS=[('neighbor_0275','KH0275','p75','p76','neighbor'),('neighbor_0500','KH0500','p134','p135','neighbor'),
       ('family_181','KH0517','p181s1','p181s1s1','parent_child'),('family_182','KH0517','p182s1','p182s1s1','parent_child')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2),encoding='utf8',newline='\n')
def save(name,pcm):
    assert pcm.dtype==np.dtype('<i2') and np.max(np.abs(pcm.astype(np.int32)))<32767
    p=OUT/name
    with wave.open(str(p),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sound.SR);w.writeframes(pcm.tobytes())
    with wave.open(str(p),'rb') as w:
        assert w.getnframes()==len(pcm) and w.getframerate()==sound.SR and w.getnchannels()==1
    return dict(path=p.relative_to(ROOT).as_posix(),filename=name,sha256=sha(p),seconds=len(pcm)/sound.SR,
        peak=float(np.max(np.abs(pcm.astype(np.int32))))/32767)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    recipepath=ROOT/'reports/transcription/audio/recipes/color_drums_v1/recipe.json';recipe=json.loads(recipepath.read_text())
    renderer=Path(sound.__file__)
    assert hashlib.sha256(renderer.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==recipe['renderer_lf_canonical_sha256']
    kp=ROOT/'data/processed/khipus.json';sp=ROOT/'data/processed/sequences.json'
    khipus={k['id']:k for k in json.loads(kp.read_text())};sequences=json.loads(sp.read_text())
    samples={color:sound.drum(color) for color in ['AB','W:AB']}
    records=[];groups=[];waveforms={};timelines=[];sources={kp,sp,recipepath,renderer}
    for pairid,kid,aid,bid,relation in PAIRS:
        k=khipus[kid];cords={c['id']:c for c in k['cords']};a,b=cords[aid],cords[bid]
        sources.add(ROOT/k['source'])
        if relation=='parent_child':
            assert b['parent']==aid
            evidence=dict(parent=aid,child=bid,field='child.parent')
        else:
            assert a['parent']==b['parent']
            siblings=[c['id'] for c in k['cords'] if c['parent']==a['parent']]
            assert siblings.index(bid)==siblings.index(aid)+1
            evidence=dict(shared_parent=a['parent'],catalog_sibling_indices=[siblings.index(aid),siblings.index(bid)],
                limitation='Catalog-consecutive siblings; no measured lateral attachment distance inferred.')
        trackinfo=[]
        for c in [a,b]:
            assert c['color'] in samples and len(c['knots'])>=2 and all(n['eligible'] and n['type'] in ['E','L','S'] for n in c['knots'])
            s=next(s for s in sequences if s['kind']=='individual_knot' and s['khipu']==kid and s['cord']==c['id'])
            assert s['tokens']==[n['raw'] for n in c['knots']]
            pos=[F(str(n['position_cm'])) for n in c['knots']]
            assert pos==[F(str(p)) for p in s['coordinates']] and all(y>x for x,y in zip(pos,pos[1:]))
            onsets=[(p-pos[0])*SCALE for p in pos]
            trackinfo.append(dict(cord=c['id'],parent=c['parent'],color=c['color'],source_row=c['source_row'],sequence_id=s['id'],source_event_ids=s['event_ids'],
                raw_tokens=s['tokens'],positions_cm=list(map(str,pos)),relative_onsets_seconds=list(map(str,onsets)),notes=c['raw']['Notes']))
        # Every phase condition for a pair uses exactly the same period.
        cycle_seconds=max(F(t['relative_onsets_seconds'][-1]) for t in trackinfo)+max(map(abs,OFFSETS))+1
        nframes=round(float(cycle_seconds)*sound.SR);reel=[];elapsed=0.;pairvariants=[]
        for offset in OFFSETS:
            tag=('minus' if offset<0 else 'plus' if offset>0 else 'zero')+str(round(abs(float(offset))*1000)).zfill(3)+'ms'
            vid=pairid+'_'+tag;mix=np.zeros(nframes);events=[]
            # Offset is B minus A. Shift both globally if B leads, keeping all samples positive.
            global_shift=max(-offset,F(0));delays=[global_shift,global_shift+offset]
            assert delays[1]-delays[0]==offset
            for c,track,delay in zip([a,b],trackinfo,delays):
                relative=list(map(F,track['relative_onsets_seconds']));actual=[]
                for i,t in enumerate(relative):
                    eventtime=F(1,10)+delay+t;start=round(float(eventtime)*sound.SR);sample=samples[c['color']]
                    assert start+len(sample)<=nframes
                    mix[start:start+len(sample)]+=sample;actual.append(eventtime)
                    assert abs(start/sound.SR-float(eventtime))<=.500001/sound.SR
                    events.append(dict(cord=c['id'],source_event_id=track['source_event_ids'][i],raw_token=track['raw_tokens'][i],color=c['color'],
                        onset_seconds=str(eventtime),onset_frame=start,position_cm=track['positions_cm'][i],velocity=1))
                assert [y-x for x,y in zip(actual,actual[1:])]==[y-x for x,y in zip(relative,relative[1:])]
                positions=list(map(F,track['positions_cm']))
                assert all((y-x)/(p2-p1)==SCALE for x,y,p1,p2 in zip(actual,actual[1:],positions,positions[1:]))
            pcm=np.rint(sound.master(mix)*32767).astype('<i2');output=save(vid+'.wav',pcm);waveforms[vid]=pcm
            label=f'{kid} {aid} + {bid}; B offset {float(offset):+.3f}s'
            record=dict(variant_id=vid,pair_id=pairid,label=label,khipu=kid,cord_a=aid,cord_b=bid,relationship=relation,relationship_evidence=evidence,
                second_cord_offset_seconds=str(offset),second_cord_offset_ms=round(float(offset)*1000),
                meaning='Negative:B starts before A. Positive:B starts after A. Zero:first knots together.',
                global_playback_shift_seconds=str(global_shift),cycle_seconds=str(cycle_seconds),cycle_frames=nframes,
                track_sources=trackinfo,event_count=len(events),events=events,audio=output,listener_rating='not yet rated',statistical_status='Exploratory listening condition; no inference or best-match selection.')
            records.append(record);pairvariants.append(vid)
            # A compact audition reel gives three complete unchanged repeats per offset.
            for _ in range(3):reel.append(pcm)
            segment_frames=3*len(pcm)
            timelines.append(dict(pair_id=pairid,variant_id=vid,offset_ms=record['second_cord_offset_ms'],start_seconds=elapsed,end_seconds=elapsed+segment_frames/sound.SR,cycles=3))
            elapsed+=segment_frames/sound.SR
            if offset!=OFFSETS[-1]:
                pause=np.zeros(round(.65*sound.SR),dtype='<i2');reel.append(pause);elapsed+=len(pause)/sound.SR
        demo=save(pairid+'_offset_sweep.wav',np.concatenate(reel))
        groups.append(dict(pair_id=pairid,khipu=kid,cord_a=aid,cord_b=bid,relationship=relation,variants=pairvariants,demo=demo))
    assert len(records)==20 and len(groups)==4
    dump(OUT/'variants.json',records);dump(OUT/'sweep_timelines.json',timelines)
    fields=['variant_id','pair_id','khipu','cord_a','cord_b','relationship','second_cord_offset_ms','event_count','cycle_seconds','listener_rating','notes']
    with (OUT/'listening_log.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(records)
    manifest=dict(schema='khipu-drum-offset-audition/1.0',recipe_id='color_drums_v1',conditions=20,pairs=groups,
        offsets_seconds=list(map(str,OFFSETS)),selection='Two first eligible mixed-color catalog-neighbor pairs and two mixed-color KH0517 parent/child pairs. Selected by structure/data coverage,not listening or song similarity.',
        unchanged=dict(color_drums=recipe['color_drums'],seconds_per_cm=str(SCALE),sample_source=renderer.relative_to(ROOT).as_posix(),one_strike_per_knot=True,
            drum_samples=True,mastering='Original tanh drive3 then95percent peak',accents_added=False,fills_added=False),
        changed='Only second-cord phase relative to first; fixed period within each pair allows comparison. Repeated cycle wrap is an audition assumption.',
        exclusion='No unresolved grouped knots; no new color mappings introduced. Top-level KH0517 pendants with unresolved knot groups are not silently substituted.',
        controls='No random-pair or shuffled-spacing controls in this listening pack. All conditions retained; no claim of historical decoding or significance.',
        source_inputs=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in sorted(sources)],
        validation='Sibling adjacency and parent fields checked; complete raw event coordinates; every intra-cord interval invariant to phase,one global0.45s/cm; sample rounding<=half frame; all20 cases rendered; WAV counts/peaks checked.',
        playback='Single-cycle files repeat indefinitely in the player. Reels audition offsets in ascending order,three cycles each,with0.65second pauses between conditions.')
    dump(OUT/'manifest.json',manifest)
    # Verify that each reel segment contains the exact saved single-cycle PCM repeated three times.
    for group in groups:
        with wave.open(str(ROOT/group['demo']['path']),'rb') as w:reel=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
        cursor=0
        for i,vid in enumerate(group['variants']):
            block=waveforms[vid]
            for _ in range(3):assert np.array_equal(reel[cursor:cursor+len(block)],block);cursor+=len(block)
            if i<4:cursor+=round(.65*sound.SR)
        assert cursor==len(reel)
    dump(OUT/'validation.json',dict(status='passed',pair_count=4,conditions=20,source_intervals_preserved=True,relationships_checked=True,
        repeated_reel_segments_pcm_identical=True,source_samples_unchanged=True,clipped_samples=0,listener_outcomes_not_assumed=True))
    cards=[]
    for g in groups:
        buttons=''.join(f'<button data-id="{v}">{next(r["second_cord_offset_ms"] for r in records if r["variant_id"]==v):+d} ms</button>' for v in g['variants'])
        title=f'{g["khipu"]}: {g["cord_a"]} + {g["cord_b"]}'
        cards.append(f'<section><h2>{html.escape(title)}</h2><p>{html.escape(g["relationship"].replace("_","/"))}. Offset applies to {html.escape(g["cord_b"])}.</p><div class="buttons">{buttons}</div><p><a href="{g["demo"]["filename"]}">Audition all five offsets,three repeats each</a></p></section>')
    playerdata={r['variant_id']:dict(file=r['audio']['filename'],label=r['label']) for r in records}
    doc='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cord pair offset listening</title>
<style>body{font:17px/1.5 system-ui;margin:24px auto;padding:0 18px;max-width:940px;background:#f7f6f1;color:#173331}section{background:white;border:1px solid #c7d5ce;border-radius:12px;padding:16px;margin:20px 0}h2{font-size:20px}.buttons{display:flex;flex-wrap:wrap;gap:9px}button{padding:12px 18px;border:1px solid #42726a;border-radius:6px;background:white;color:#173331;cursor:pointer;font-size:16px}button.active{background:#17665b;color:white}.player{position:sticky;top:0;background:#f7f6f1;padding:12px 0;border-bottom:1px solid #aaa}audio{width:100%}</style>
<h1>Neighbor and parent/child cord loops</h1><p>Choose a pair and starting offset. The chosen cycle loops until paused. Negative:second cord leads;positive:second cord follows. Drum sounds and within-cord knot spacing are unchanged.</p>
<div class="player"><strong id="status">Choose an offset below</strong><audio id="audio" controls loop preload="none"></audio></div>'''+''.join(cards)+'''
<p>AB:low drum;W:AB:higher drum. Same0.45seconds/cm as saved recipe. Pair selection,starting phase and loop boundary are exploratory assumptions. No condition has been declared a successful historical decoding.</p>
<p><a href="variants.json">All source events and offsets</a> · <a href="sweep_timelines.json">Reel timelines</a> · <a href="listening_log.csv">Listening log</a></p>
<script>const variants='''+json.dumps(playerdata)+''';const audio=document.getElementById('audio');for(const button of document.querySelectorAll('button[data-id]'))button.addEventListener('click',async()=>{const v=variants[button.dataset.id];audio.pause();audio.src=v.file;audio.loop=true;document.getElementById('status').textContent=v.label;document.querySelectorAll('button').forEach(b=>b.classList.remove('active'));button.classList.add('active');try{await audio.play()}catch(e){document.getElementById('status').textContent=v.label+' — press Play to listen';}});</script></html>'''
    (OUT/'player.html').write_text(doc,encoding='utf8',newline='\n')
    assert all((OUT/r['audio']['filename']).is_file() for r in records)
    print(json.dumps(dict(conditions=20,groups=groups),indent=2))
if __name__=='__main__':main()
