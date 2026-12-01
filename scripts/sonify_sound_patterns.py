"""Audible comparisons with fixed global rules, plus actual-score and shuffle references.

No per-note fitting. Source pitch comparisons use a fixed one-octave mapping,
historical notes use only a global transposition. Isolated demonstrations separate
pitch/contour, onset spacing and hold duration. Combined clips preserve disagreements.
"""
from pathlib import Path
import csv,hashlib,json,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from artifacts import write_audio,color_code,PROGRAMS
from search_sound_patterns import load,feature_transform,ROOT,OUT,canonical_gaps

def scale_range(values,low,high):
    x=np.asarray(values,float)
    if np.ptp(x)<1e-10:return np.full(len(x),(low+high)/2)
    return low+(x-x.min())/np.ptp(x)*(high-low)

def mapped_values(choice):
    x=np.array(choice['feature_values'],float)
    if choice['transform']=='categorical_direction_mapping':
        return np.where(x==-1,choice['twist_mapping']['S'],choice['twist_mapping']['Z'])
    t=feature_transform(x[None,:],choice['transform'])[0]
    return t*(1 if choice['correlation']>=0 else -1)

def isolated_audio(choice):
    x=mapped_values(choice);y=np.array(choice['target_values'],float);n=len(choice['music_events'])
    if choice['music_feature']=='pitch_level':
        kp=np.rint(scale_range(x,60,72)).astype(int);mp=np.array([e['pitch_midi'] for e in choice['music_events']],int);mp=mp-mp.min()+60
        return kp,mp,np.full(n,.35),np.full(n,.35),'Pitch-level comparison, even onsets; one-octave experimental scale'
    if choice['music_feature']=='pitch_direction':
        kp=60+np.r_[0,np.cumsum(2*x)].astype(int);mp=np.array([e['pitch_midi'] for e in choice['music_events']],int);mp=mp-mp.min()+60
        return kp,mp,np.full(n,.35),np.full(n,.35),'Contour comparison, even onsets; fixed two-semitone steps for tactile changes'
    if choice['music_feature']=='pitch_interval_size':
        kp=55+np.r_[0,np.cumsum(np.rint(scale_range(x,0,4)))].astype(int);mp=55+np.r_[0,np.cumsum(y)].astype(int)
        return kp,mp,np.full(n,.35),np.full(n,.35),'Interval-size-only comparison; both clips rise to avoid borrowing historical directions'
    kh=scale_range(x,.15,.85);mh=scale_range(y,.15,.85)
    return np.full(n,60),np.full(n,60),kh,mh,'Hold-duration-only comparison, one-second onsets; pitches held constant'

def selected_coordinates(seq,choice,n):
    start=choice['source_start'];count=n+1 if choice['feature']=='gaps' and choice['music_feature'] in ['pitch_level','hold'] else n
    indices=list(range(start,start+count))
    if choice['reverse']:indices=indices[::-1]
    return indices,[seq['coordinates'][i] for i in indices]

def create_case(row,choice,seq,details,index):
    n=row['note_count'];stem=f"case_{index:02}_{row['khipu']}_{row['cord']}_{choice['rule']}"
    directory=ROOT/'audio/sound_patterns';directory.mkdir(parents=True,exist_ok=True)
    kp,mp,kh,mh,label=isolated_audio(choice);channel=color_code(row['color'])%8
    step=1.1 if choice['music_feature']=='hold' else .5;onsets=np.arange(n)*step
    specs={
        'khipu_isolated':(kp,onsets,kh),
        'historical_isolated':(mp,onsets,mh),
    }
    indices,coords=selected_coordinates(seq,choice,n)
    # For a gap-to-level mapping the N sounds correspond to the N traversed gap starts.
    sounded_coords=coords[:n]
    source_times=np.r_[0,np.cumsum(np.abs(np.diff(sounded_coords)))];source_times=source_times/(np.mean(np.diff(source_times)) or 1)*.5
    reference_times=np.array([e['onset_beats'] for e in choice['music_events']]);ref_scale=.5/np.mean(np.diff(reference_times));reference_times=(reference_times-reference_times[0])*ref_scale
    tokens=[seq['tokens'][i] for i in indices[:n]]
    import re
    weights=[]
    for token in tokens:
        match=re.match(r'(\d+)([A-Z]+)',token);turns=int(match[1]);typ=match[2]
        weights.append(1. if typ=='S' else (2. if typ=='E' else max(.25,turns/2)))
    weights=np.array(weights);holds_by_type=.35*weights/np.exp(np.log(weights).mean())
    forward_gaps=np.abs(np.diff(coords));holds_by_gap=.8*np.r_[np.diff(source_times),np.diff(source_times)[-1]]
    specs.update(khipu_combined_type_holds=(kp,source_times,holds_by_type),khipu_combined_gap_holds=(kp,source_times,holds_by_gap))
    historical_pitch=np.array([e['pitch_midi'] if e['pitch_midi'] is not None else 60 for e in choice['music_events']])
    has_pitch=all(e['pitch_midi'] is not None for e in choice['music_events'])
    historical_pitch=historical_pitch-historical_pitch.min()+60
    specs['historical_combined']=(historical_pitch,reference_times,np.array([e['duration_beats'] for e in choice['music_events']])*ref_scale)
    rng=np.random.default_rng(20261130+index);order=rng.permutation(n)
    specs['shuffled_khipu_isolated']=(kp[order],onsets,kh[order])
    montage_notes=[];montage_times=[];montage_holds=[];montage_sections=[];montage_cursor=0.
    for name in ['khipu_isolated','historical_isolated','shuffled_khipu_isolated']:
        notes,times,holds=specs[name]
        montage_sections.append(dict(source=name,start_seconds=montage_cursor))
        montage_notes.extend(notes);montage_times.extend(times+montage_cursor);montage_holds.extend(holds)
        montage_cursor+=float(np.max(times+holds))+.9
    specs['compare_khipu_then_score_then_shuffle']=(montage_notes,np.array(montage_times),montage_holds)
    files={}
    for name,(notes,times,holds) in specs.items():
        events=[(float(t),int(p),channel,float(d)) for p,t,d in zip(notes,times,holds)]
        out=directory/f'{stem}_{name}';write_audio(events,out)
        files[name]=dict(wav=out.with_suffix('.wav').relative_to(ROOT).as_posix(),midi=out.with_suffix('.mid').relative_to(ROOT).as_posix(),events=[dict(onset_seconds=t,pitch_midi=p,hold_seconds=d,channel=ch) for t,p,ch,d in events])
    tests=[]
    detail=next(d for d in details if d['sequence_id']==row['sequence_id'])
    for null in detail['nulls']:
        scores=np.array(null['scores']);hits=int(np.count_nonzero(scores>=choice['score']-1e-10))
        p=hits/len(scores) if null['exact'] else (hits+1)/(len(scores)+1)
        tests.append(dict(block_size=null['block_size'],p=float(p),method=null['method'],draws=len(scores),possible_orders=null['possible_orders']))
    result=dict(id=stem,khipu=row['khipu'],alias=row['alias'],cord=row['cord'],color=row['color'],instrument_channel=channel,instrument_program=PROGRAMS[channel],
                source=row['source'],source_row=row['source_row'],coordinate_indices=indices,physical_coordinates_cm=coords,source_tokens=[seq['tokens'][i] for i in indices],
                note_count=n,physical_knot_count=len(coords),choice=choice,audio_rules=label,
                nulls=tests,robust_p_estimate=max(t['p'] for t in tests),p_bonferroni=row['p_bonferroni'],family_tests=row['family_tests'],
                reference_pitches_known=has_pitch,files=files,montage_sections=montage_sections,
                warning='Experimental sonification, not authentic reconstructed Inca music; the historical rhythm reference is partial where its score transcription is partial.')
    fig,axes=plt.subplots(3,1,figsize=(11,8),layout='constrained')
    axes[0].plot(np.arange(len(choice['feature_values']))+1,choice['feature_values'],'o-',color='#a14e2c',label='Recorded physical / tactile feature')
    axes[0].set(xlabel='Event / gap index',ylabel='Original feature value',title=f"{row['khipu']} ({row['alias']}) / {row['cord']} · {choice['rule']}");axes[0].legend()
    axes[1].plot(np.arange(len(choice['target_values']))+1,choice['target_values'],'s-',color='#177a79',label=f"{choice['song']} / {choice['voice']} mm. {choice['measure_start']}–{choice['measure_end']}")
    axes[1].set(xlabel='Musical event / interval index',ylabel='Recorded musical feature');axes[1].legend()
    axes[2].hist(detail['nulls'][0]['scores'],bins=25,color='#b9c9bd',label='Null maximum over all tested sound rules')
    axes[2].axvline(choice['score'],color='#a14e2c',label=f"Selected resemblance: {choice['score']:.3f}")
    axes[2].set(xlabel='Search score (higher = closer)',ylabel='Null orders',title=f"Joint order null p≈{tests[0]['p']:.3f}; adjusted conservative p={row['p_bonferroni']:.3f}");axes[2].legend()
    fig.suptitle('EXPERIMENTAL PATTERN COMPARISON · no validated musical decoding',fontsize=12)
    chart=OUT/f'{stem}.png';fig.savefig(chart,dpi=150);plt.close(fig);result['chart']=chart.relative_to(ROOT).as_posix()
    return result

def main():
    rows=load('reports/sound_patterns/matches.json');details=load('reports/sound_patterns/null_details.json');seqs={s['id']:s for s in load('data/processed/sequences.json')}
    requested=[('KH0679:p35:r0','knot_twist_to_pitch_direction'),('KH0016:p1s1:r0','spacing_to_pitch_level'),('KH0095:p1:r2','knot_type_and_turns_to_hold')]
    cases=[]
    for i,(sid,rule) in enumerate(requested,1):
        row=next(r for r in rows if r['sequence_id']==sid and r['note_count']==8);choice=next(c for c in row['best_by_rule'] if c['rule']==rule)
        cases.append(create_case(row,choice,seqs[sid],details,i))
    # Every unique raw full color string gets the same program/channel assignment.
    # Each cord supplies its longest eligible fragment as a possible verse; no unknown gap is bridged.
    source=[s for s in seqs.values() if s['khipu']=='KH0326' and s['kind']=='individual_knot']
    longest={}
    for s in source:
        if s['cord'] not in longest or len(s['coordinates'])>len(longest[s['cord']]['coordinates']):longest[s['cord']]=s
    events=[];verse_records=[];cursor=0.;seen_colors=set();verses=[]
    for s in longest.values():
        if s['color'] not in seen_colors and s['color'] not in [None,'','PK']:
            seen_colors.add(s['color']);verses.append(s)
        if len(verses)==8:break
    for s in verses:
        coords=np.array(s['coordinates']);time=(coords-coords[0])*.15
        gaps=canonical_gaps(s['coordinates']);levels=np.r_[gaps,gaps[-1]];notes=np.rint(scale_range(-levels,60,72)).astype(int)
        channel=color_code(s['color'])%8
        verse_events=[(float(cursor+t),int(p),channel,.35) for t,p in zip(time,notes)];events.extend(verse_events)
        verse_records.append(dict(sequence_id=s['id'],cord=s['cord'],color=s['color'],channel=channel,program=PROGRAMS[channel],start_seconds=cursor,coordinates_cm=coords.tolist(),events=verse_events))
        cursor+=float(time[-1])+.8
    name=ROOT/'audio/sound_patterns/verse_fragments_KH0326_color_instruments';write_audio(events,name)
    manifest=dict(label='Experimental sonification, not authentic reconstructed Inca music',cases=cases,
                  verse_demo=dict(khipu='KH0326',wav=name.with_suffix('.wav').relative_to(ROOT).as_posix(),midi=name.with_suffix('.mid').relative_to(ROOT).as_posix(),verses=verse_records,
                                  rule='Longest eligible measured fragment per cord; choose the first cord for each distinct recorded color, up to eight colors, in source order. Each is a separate possible verse. Color SHA256 first four bytes mod 8 selects the fixed instrument palette; hash collisions can share an instrument. Close spacing maps high in a fixed C4–C5 range; onsets 0.15 seconds/cm, holds 0.35 seconds. The last pitch repeats the preceding gap-derived pitch because there is no following gap; this explicit boundary convention is sonification-only and is not part of the statistical test.'),
                  global_rules=['One-octave C4–C5 scale for spacing→pitch-level demos; historical pitch clips only transpose globally, with no interval fitting.',
                                'Isolated clips equalize onset times to expose pitch/contour or hold patterns. Combined clips retain timing differences.',
                                'Alternative holds use type/turn weights or 80% of next onset gap. The final next-gap hold repeats the preceding gap, an explicit boundary convention.',
                                'Unknown historical pitches are never reconstructed; such references play one pitch to demonstrate timing/holds only.',
                                'Every audio event and source coordinate is retained in this manifest; shuffled clips use seed 20261130+case index.'])
    (ROOT/'audio/sound_patterns/manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf8')
    print('Created',sum(len(c['files']) for c in cases)+1,'new MIDI/WAV pairs')
if __name__=='__main__':main()
