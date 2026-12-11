"""Freeze/reproduce the KH0517 recipe, then apply it unchanged to KH0441."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,wave,math,zipfile
import numpy as np
import render_color_drums_KH0517 as original
ROOT=Path(__file__).resolve().parents[3];AUDIO=Path(__file__).resolve().parent
ARCHIVE=AUDIO/'recipes/color_drums_v1';OUT=AUDIO/'2026-12-11/KH0441_color_drums_v1'
SCALE=F(9,20);COLORS=['AB','W:AB'];FIRST_IDS=['p180s1','p180s1s1','p181s1','p181s1s1','p182s1','p182s1s1']
def dump(p,v):p.write_text(json.dumps(v,indent=2),encoding='utf8',newline='\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(k,ids,sequences):
    lookup={c['id']:c for c in k['cords']};samples={color:original.drum(color) for color in COLORS};tracks=[];events=[];cordinfo=[]
    for cid in ids:
        c=lookup[cid];s=next(s for s in sequences if s['khipu']==k['id'] and s['cord']==cid and s['kind']=='individual_knot')
        assert s['tokens']==[n['raw'] for n in c['knots']]
        pos=[F(str(n['position_cm'])) for n in c['knots']];assert pos==[F(str(p)) for p in s['coordinates']]
        assert all(n['eligible'] for n in c['knots']) and all(b>a for a,b in zip(pos,pos[1:]))
        relative=[(p-pos[0])*SCALE for p in pos];nframes=round((float(relative[-1])+1)*original.SR)
        track=np.zeros(nframes);sample=samples[c['color']]
        for i,(n,onset) in enumerate(zip(c['knots'],relative)):
            start=round((.1+float(onset))*original.SR);assert start+len(sample)<=nframes
            track[start:start+len(sample)]+=sample
            events.append(dict(cord=cid,color=c['color'],raw_token=n['raw'],source_event_id=s['event_ids'][i],source_row=c['source_row'],
                position_cm=str(pos[i]),relative_onset_seconds=str(onset),audio_start_frame=start,knot_type=n['type'],turn_count=n['count_or_turns'],velocity=1))
        assert all((b-a)/(p2-p1)==SCALE for a,b,p1,p2 in zip(relative,relative[1:],pos,pos[1:]))
        tracks.append(track);cordinfo.append(dict(cord=cid,parent=c['parent'],color=c['color'],source_row=c['source_row'],events=len(pos),complete_recorded_cord=True,
            positions_cm=list(map(str,pos)),onsets_seconds=list(map(str,relative)),notes=c['raw']['Notes']))
    together=np.zeros(max(map(len,tracks)))
    for track in tracks:together[:len(track)]+=track
    seq=[]
    for track in tracks:seq.extend([track,np.zeros(round(.6*original.SR))])
    sequential=np.concatenate(seq[:-1])
    return together,sequential,events,cordinfo
def pcm(y):return np.rint(original.master(y)*32767).astype('<i2')
def save(stem,y,repeats):
    data=pcm(y);assert np.max(np.abs(data.astype(np.int32)))<32767
    p=OUT/(stem+'.wav')
    with wave.open(str(p),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(original.SR);w.writeframes(data.tobytes()*repeats)
    with wave.open(str(p),'rb') as w:
        assert w.getnframes()==len(data)*repeats and w.getframerate()==original.SR
        result=w.readframes(w.getnframes());block=data.tobytes();assert all(result[i*len(block):(i+1)*len(block)]==block for i in range(repeats))
    return dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),seconds=len(data)*repeats/original.SR,cycles=repeats,peak=float(np.max(np.abs(data.astype(np.int32))))/32767,
        rms=float(np.sqrt(np.mean((data.astype(float)/32767)**2))),identical_loop_blocks=True)
def main():
    ARCHIVE.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
    kpath=ROOT/'data/processed/khipus.json';spath=ROOT/'data/processed/sequences.json'
    khipus={k['id']:k for k in json.loads(kpath.read_text())};sequences=json.loads(spath.read_text())
    first=ROOT/'reports/transcription/audio/2026-12-11/KH0517_six_cords/color_drums/manifest.json';reference=json.loads(first.read_text())
    old_t,old_s,_,_=build(khipus['KH0517'],FIRST_IDS,sequences);reproduction=[]
    for key,audio in [('together_single',old_t),('sequential_single',old_s)]:
        path=ROOT/reference['outputs'][key]['path'];assert sha(path)==reference['outputs'][key]['sha256']
        with wave.open(str(path),'rb') as w:expected=w.readframes(w.getnframes())
        assert pcm(audio).tobytes()==expected
        reproduction.append(dict(output=key,path=path.relative_to(ROOT).as_posix(),sha256=sha(path),pcm_identical=True))
    renderer=Path(original.__file__);frozen=ARCHIVE/'original_KH0517_renderer.py.txt'
    frozen.write_bytes(renderer.read_bytes())
    # Preserve the complete original source/event/output manifest, not only a recipe summary.
    dump(ARCHIVE/'original_KH0517_manifest.json',reference)
    archive=ARCHIVE/'original_recipe_sources.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name,data in [('render_color_drums_KH0517.py',renderer.read_bytes()),('KH0517_manifest.json',first.read_bytes())]:
            info=zipfile.ZipInfo(name,date_time=(2026,12,11,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
    with zipfile.ZipFile(archive) as z:
        assert z.read('render_color_drums_KH0517.py')==renderer.read_bytes() and z.read('KH0517_manifest.json')==first.read_bytes()
    recipe=dict(recipe_id='color_drums_v1',source_commit='844489e',source_renderer=renderer.relative_to(ROOT).as_posix(),renderer_sha256=sha(renderer),
        renderer_lf_canonical_sha256=hashlib.sha256(renderer.read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
        frozen_renderer=frozen.relative_to(ROOT).as_posix(),first_recording_manifest_sha256=sha(first),byte_exact_sources_archive=archive.relative_to(ROOT).as_posix(),archive_sha256=sha(archive),
        color_drums={'AB':'original synthetic low drum,seed517','W:AB':'original synthetic higher drum,seed518'},
        event_rule='One equal-velocity strike per individually located recorded knot; no turn-count accents,extra beats,fills or song inputs.',
        timing=dict(seconds_per_cm=str(SCALE),first_knot_seconds='.1',per_cord_cycle='last relative onset +1second',sequential_inter_cord_gap_seconds='.6',
            simultaneous='First knots aligned; timing within each cord preserved. Cross-cord synchronization unknown.',loops='Repeat whole cycle enough times to reach at least72seconds.'),
        synthesis=dict(sample_rate=44100,sample_duration_seconds='.65',mastering='original tanh(3*mix/peak),then95percent peak;mono',
            instrument_identity='Illustrative color-to-drum assignment,not an established historical decoding.'),
        original_set=dict(khipu='KH0517',cords=FIRST_IDS),original_reproduction_checks=reproduction)
    dump(ARCHIVE/'recipe.json',recipe)
    k=khipus['KH0441']
    # All complete >=2-event runs with the same two colors and ordinary individually eligible knot records.
    ids=[];exclusions=[]
    for c in k['cords']:
        if c['color'] not in COLORS:continue
        good=len(c['knots'])>=2 and all(n['eligible'] and n['type'] in ['S','L','E'] and n['position_cm'] is not None for n in c['knots'])
        match=any(s['khipu']==k['id'] and s['cord']==c['id'] and s['kind']=='individual_knot' and s['tokens']==[n['raw'] for n in c['knots']] for s in sequences)
        if good and match:ids.append(c['id'])
        else:exclusions.append(dict(cord=c['id'],reason='Not a complete >=2-event ordinary individually resolved run under this selection policy.'))
    assert ids==['p43','p59s1','p64s2','p71','p80']
    together,sequential,events,cordinfo=build(k,ids,sequences);assert len(events)==11
    outputs={}
    for name,audio in [('together',together),('one_after_another',sequential)]:
        repeats=math.ceil(72/(len(audio)/original.SR))
        outputs[name]=save('KH0441_'+name+'_looped',audio,repeats)
        outputs[name+'_single']=save('KH0441_'+name+'_once',audio,1)
    manifest=dict(recipe_id=recipe['recipe_id'],recipe_path=(ARCHIVE/'recipe.json').relative_to(ROOT).as_posix(),recipe_sha256=sha(ARCHIVE/'recipe.json'),
        khipu=k['id'],alias=k['metadata']['Aliases'],whole_khipu=False,selection='All complete >=2-event individually resolved E/L/S runs in the same AB,W:AB categories. No song match or audio ranking used.',
        cord_count=len(ids),knot_events_per_cycle=len(events),cords=cordinfo,events=events,excluded_same_color_cords=exclusions,
        color_drums=recipe['color_drums'],mapping_or_timing_changes=False,source_manifest_for_previous_set=first.relative_to(ROOT).as_posix(),
        inputs=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in [kpath,spath,ROOT/k['source'],renderer]],
        outputs=outputs,validation='Original KH0517 together/sequential PCM reproduced byte-for-byte; all11 new raw records/positions matched; same ratio-preserving timing,color samples and master; nonclipping WAVs and identical repeats checked.',
        uncertainty='Cross-cord phase,loop closure,drum identification and absolute tempo are playback assumptions. This is a percussion hypothesis,not proof of intended music.')
    dump(OUT/'manifest.json',manifest)
    (OUT/'continuous_player.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><title>KH0441 color drum recipe v1</title>
<style>body{font:18px/1.5 system-ui;max-width:760px;margin:32px}audio{display:block;width:100%;margin:12px 0 28px}</style>
<h1>KH0441 drum loops</h1><p>Five cords,11 knots. Exact saved KH0517 color drum recipe. AB:low drum;W:AB:higher drum.</p>
<h2>Together</h2><audio controls loop preload="metadata" src="KH0441_together_once.wav"></audio>
<h2>One after another</h2><audio controls loop preload="metadata" src="KH0441_one_after_another_once.wav"></audio>
<p>Measured knot spacing retained at0.45seconds/cm. No beat-grid snapping,fills or song alignment. Starts/loop closure are listening choices.</p></html>''',encoding='utf8',newline='\n')
    print(json.dumps(dict(original_reproduced=True,cords=ids,events=11,outputs=outputs),indent=2))
if __name__=='__main__':main()
