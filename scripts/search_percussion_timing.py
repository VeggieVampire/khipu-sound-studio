"""Exact onset-gap audit; missing twist is not evidence of percussion.

Individual knots only; rational ratios with one tempo scale, no rounding.
No drum transcriptions or annotated musical accents are available here.
"""
import json
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter

ROOT=Path(__file__).resolve().parents[1]
def signature(x):return tuple(v/x[0] for v in x)

def main():
    kh=json.loads((ROOT/'data/processed/khipus.json').read_text())
    seq=json.loads((ROOT/'data/processed/sequences.json').read_text())
    music=json.loads((ROOT/'data/processed/music.json').read_text())
    other=json.loads((ROOT/'data/processed/unrelated_music.json').read_text())
    old={(r['sequence_id'],r['event_count']):r for r in json.loads((ROOT/'reports/matches.json').read_text()) if r['kind']=='individual_knot'}
    cords={(k['id'],c['id']):c for k in kh for c in k['cords']}
    counts=Counter();examples=[];joint=[]
    for n in [8,4]:
        indexes={}
        for name,parts in [('historical',music),('bach',other)]:
            index=defaultdict(list)
            for part in parts:
                for start in range(len(part['events'])-n+1):
                    ev=part['events'][start:start+n]
                    onsets=[F(str(e['onset_beats'])) for e in ev]
                    gaps=[b-a for a,b in zip(onsets,onsets[1:])]
                    if min(gaps)<=0:continue
                    index[signature(gaps)].append(dict(song=part['song'],voice=part['voice'],start_measure=ev[0]['measure'],end_measure=ev[-1]['measure'],
                                                       gaps_beats=list(map(str,gaps)),holds_beats=[str(e['duration_beats']) for e in ev]))
            indexes[name]=index
        for s in seq:
            if s['kind']!='individual_knot' or len(s['tokens'])<n:continue
            cord=cords[s['khipu'],s['cord']];lookup={k['raw']:k for k in cord['knots']}
            for start in range(len(s['tokens'])-n+1):
                tokens=s['tokens'][start:start+n];twists=[lookup[t]['twist'] for t in tokens]
                status='unknown_present' if any(t=='U' for t in twists) or cord['twist']=='U' else ('fully_S_Z' if all(t in ['S','Z'] for t in twists) else 'other_recorded_label')
                coords=list(map(lambda v:F(str(v)),s['coordinates'][start:start+n]))
                gaps=[b-a for a,b in zip(coords,coords[1:])]
                uniform=len(set(gaps))==1;prefix=f'{n}:{status}:{"uniform" if uniform else "nonuniform"}'
                counts[prefix+':windows']+=1
                found=False;control=False
                for reverse in [False,True]:
                    x=gaps[::-1] if reverse else gaps;sig=signature(x)
                    control |= sig in indexes['bach']
                    if sig not in indexes['historical']:continue
                    found=True;t=indexes['historical'][sig][0]; previous=old[s['id'],n]
                    examples.append(dict(khipu=s['khipu'],cord=s['cord'],source=s['source'],row=s['row'],events=n,start=start,reverse=reverse,
                                         twist_status=status,cord_twist=cord['twist'],knot_twists=twists[::-1] if reverse else twists,
                                         tokens=tokens[::-1] if reverse else tokens,uniform=uniform,physical_gaps_cm=list(map(str,x)),target=t,
                                         beats_per_cm=str(F(t['gaps_beats'][0])/x[0]),
                                         previous_timing_test_holm_p=previous['p_holm_gap_order']))
                    ordered=tokens[::-1] if reverse else tokens
                    hold_values=[F(lookup[token]['count_or_turns'] if lookup[token]['type']=='L' else 1) for token in ordered]
                    if len(set(hold_values))>1:
                        for candidate in indexes['historical'][sig]:
                            holds=list(map(F,candidate['holds_beats']))
                            if signature(hold_values)==signature(holds):
                                joint.append(dict(khipu=s['khipu'],cord=s['cord'],row=s['row'],events=n,start=start,reverse=reverse,twist_status=status,
                                                  physical_gaps_cm=list(map(str,x)),hold_weights=list(map(str,hold_values)),target=candidate,
                                                  beats_per_cm=str(F(candidate['gaps_beats'][0])/x[0]),hold_beats_per_weight=str(holds[0]/hold_values[0]),
                                                  rule='L turn count gives hold weight; other individual knots=1; separate global scales for onset timing and holds',
                                                  previous_timing_test_holm_p=previous['p_holm_gap_order']))
                counts[prefix+':historical_matches']+=int(found)
                counts[prefix+':bach_matches']+=int(control)
    labels=Counter(str(c['twist']) for k in kh for c in k['cords'])
    output=dict(method='Exact ratios of adjacent physical knot spacings and written note onset intervals, one tempo scale, both readings. Separate uniform pulse matches. Overlapping windows are not independent tests.',
                limits='Twist U remains unknown, not untwisted or drums. No explicitly untwisted cord label occurs in the parsed cord-twist field. Historical note timings are not drum scores. No accent annotations are available; knot count cannot validate an accent correspondence here. Existing Holm controls are linked, not new p-values. Different Bach and historical search spaces prevent direct inferential comparison of match counts.',
                cord_twist_inventory=dict(labels),counts=dict(counts),matches=examples,joint_timing_hold_matches=joint)
    (ROOT/'reports/sound_patterns/percussion_timing.json').write_text(json.dumps(output,indent=2),encoding='utf8')
    print(json.dumps(dict(cord_twist_inventory=dict(labels),counts=dict(counts)),indent=2))
    interesting=[r for r in examples if r['twist_status']=='unknown_present' and not r['uniform']]
    for r in interesting[:3]:print(json.dumps(r))
    print('Joint timing/hold matches:',len(joint))
    for r in joint[:3]:print(json.dumps(r))

if __name__=='__main__':main()
