"""Exploratory two-cord model, neighboring siblings in recorded source order.

No claim that recorded order proves ancient pairing or simultaneous reading.
Timing uses one cord's physical gaps; pitch uses the other cord's twist changes.
"""
import json,itertools
from collections import defaultdict,Counter
from fractions import Fraction as F
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def signature(x):return tuple(v/x[0] for v in x)
def feasible_scale(x,y):
    # A declared sensitivity rule, not measurement uncertainty: every predicted
    # onset interval must be within 10% of its corresponding written interval.
    lo=max(F(9,10)*b/a for a,b in zip(x,y));hi=min(F(11,10)*b/a for a,b in zip(x,y))
    return (lo+hi)/2 if lo<=hi else None

def selected_pair_control(parts):
    patterns=[]
    for p in parts:
        for i in range(len(p['events'])-3):
            events=p['events'][i:i+4]
            if any(e.get('pitch_midi') is None for e in events):continue
            gaps=[F(str(b['onset_beats']))-F(str(a['onset_beats'])) for a,b in zip(events,events[1:])]
            holds=[F(str(e['duration_beats'])) for e in events]
            if len(set(gaps))==1 and len(set(holds))==1:
                patterns.append([int(a['pitch_midi']!=b['pitch_midi']) for a,b in zip(events,events[1:])])
    result=dict(scope='Conditional diagnostic for selected p49/p50 pair; not corrected for selection across pairs')
    for block in [1,2]:
        bundles=[tuple('SZZS'[i:i+block]) for i in range(0,4,block)]
        orders={tuple(t for group in order for t in group) for order in itertools.permutations(bundles)}
        hits=sum([int(a!=b) for a,b in zip(order,order[1:])] in patterns for order in orders)
        result[f'block_{block}']=dict(orders=len(orders),matching_orders=hits,p=hits/len(orders))
    return result

def main():
    kh=json.loads((ROOT/'data/processed/khipus.json').read_text())
    seq=json.loads((ROOT/'data/processed/sequences.json').read_text())
    music=json.loads((ROOT/'data/processed/music.json').read_text())
    other=json.loads((ROOT/'data/processed/unrelated_music.json').read_text())
    runs=defaultdict(list)
    for s in seq:
        if s['kind']=='individual_knot' and len(s['tokens'])>=4:runs[s['khipu'],s['cord']].append(s)
    targets={}
    for corpus,parts in [('historical',music),('bach_control',other)]:
        for n in range(4,14):
            windows=[]
            for p in parts:
                for start in range(len(p['events'])-n+1):
                    ev=p['events'][start:start+n]
                    if any(e.get('pitch_midi') is None for e in ev):continue
                    pitches=[e['pitch_midi'] for e in ev]
                    dirs=[(b>a)-(b<a) for a,b in zip(pitches,pitches[1:])]
                    if not any(dirs):continue
                    onsets=[F(str(e['onset_beats'])) for e in ev];gaps=[b-a for a,b in zip(onsets,onsets[1:])]
                    if min(gaps)<=0:continue
                    windows.append(dict(song=p['song'],voice=p['voice'],start_index=start,start_measure=ev[0]['measure'],end_measure=ev[-1]['measure'],
                                        pitches=pitches,directions=dirs,gaps=list(map(str,gaps)),holds=[str(e['duration_beats']) for e in ev]))
            targets[corpus,n]=windows
    matches=[];counts=Counter();pairs=[]
    for k in kh:
        parents=defaultdict(list)
        for c in k['cords']:parents[c['parent']].append(c)
        for siblings in parents.values():
            for left,right in zip(siblings,siblings[1:]):
                if not runs[k['id'],left['id']] or not runs[k['id'],right['id']]:continue
                pairs.append((k['id'],left['id'],right['id']))
                for timing,pitch in [(left,right),(right,left)]:
                    tl={t['raw']:t for t in timing['knots']};pl={t['raw']:t for t in pitch['knots']}
                    for tr,pr in itertools.product(runs[k['id'],timing['id']],runs[k['id'],pitch['id']]):
                        for n in range(4,min(len(tr['tokens']),len(pr['tokens']))+1):
                            for ti in range(len(tr['tokens'])-n+1):
                                for pi in range(len(pr['tokens'])-n+1):
                                    tt=tr['tokens'][ti:ti+n];pt=pr['tokens'][pi:pi+n]
                                    twists=[pl[t]['twist'] for t in pt]
                                    if any(t not in ['S','Z'] for t in twists):continue
                                    if len(set(twists))<2:continue
                                    counts[f'{n}_source_role_windows']+=1
                                    positions=[F(str(v)) for v in tr['coordinates'][ti:ti+n]]
                                    baseg=[b-a for a,b in zip(positions,positions[1:])]
                                    baseholds=[F(tl[t]['count_or_turns'] if tl[t]['type']=='L' else 1) for t in tt]
                                    for trev,prev in itertools.product([False,True],repeat=2):
                                        gaps=baseg[::-1] if trev else baseg
                                        hold=baseholds[::-1] if trev else baseholds
                                        tw=twists[::-1] if prev else twists
                                        td=[(b=='Z')-(a=='Z') for a,b in zip(tw,tw[1:])]
                                        for corpus in ['historical','bach_control']:
                                            for target in targets[corpus,n]:
                                                y=list(map(F,target['gaps']))
                                                exact=signature(gaps)==signature(y)
                                                scale=y[0]/gaps[0] if exact else feasible_scale(gaps,y)
                                                if scale is None:continue
                                                models=[]
                                                if [int(v!=0) for v in td]==[int(v!=0) for v in target['directions']]:models.append('twist_switch_means_pitch_change')
                                                if td==target['directions']:models.append('S_to_Z_up_Z_to_S_down')
                                                if [-v for v in td]==target['directions']:models.append('S_to_Z_down_Z_to_S_up')
                                                if not models:continue
                                                holdmatch=signature(hold)==signature(list(map(F,target['holds'])))
                                                matches.append(dict(khipu=k['id'],timing_cord=timing['id'],pitch_cord=pitch['id'],timing_row=timing['source_row'],pitch_row=pitch['source_row'],
                                                                    events=n,timing_start=ti,pitch_start=pi,timing_reverse=trev,pitch_reverse=prev,corpus=corpus,
                                                                    source=f"data/raw/fieldguide/{k['id']}.xlsx",physical_gaps_cm=list(map(str,gaps)),pitch_twists=tw,
                                                                    timing_exact=exact,beats_per_cm=str(scale),max_relative_timing_error=float(max(abs(scale*a-b)/b for a,b in zip(gaps,y))),
                                                                    pitch_models=models,hold_weights=list(map(str,hold)),holds_also_match=holdmatch,
                                                                    hold_beats_per_weight=str(F(target['holds'][0])/hold[0]) if holdmatch else None,target=target))
    summary=dict(eligible_neighboring_sibling_pairs=len(pairs),source_windows=dict(counts))
    for corpus in ['historical','bach_control']:
        rows=[r for r in matches if r['corpus']==corpus]
        summary[corpus]=dict(exact_timing_pitch_matches=sum(r['timing_exact'] for r in rows),
                             exact_unique_cord_pairs=len({(r['khipu'],tuple(sorted([r['timing_cord'],r['pitch_cord']]))) for r in rows if r['timing_exact']}),
                             longest_exact=max([r['events'] for r in rows if r['timing_exact']]+[0]),
                             longest_within_ten_percent=max([r['events'] for r in rows]+[0]),
                             exact_timing_pitch_and_holds=sum(r['timing_exact'] and r['holds_also_match'] for r in rows))
    out=dict(summary=summary,method='Neighboring siblings under the same recorded parent only. Independent four-or-more-event windows aligned by event index; both roles and both readings. Timing one global scale. Twist-switch mask or global directional polarity. Holds are L turns or 1 for other individual knots, one separate global hold scale.',
             limits='Exploratory search, no new p-values. Pairing, index alignment and independent scales are hypotheses, not established ancient practice. Unknown knot twists excluded. Nonconstant pitch required. Ten percent is declared sensitivity, not source measurement precision. Bach corpus sizes differ. Full historical transcriptions remain incomplete.',
             pairs=pairs,matches=matches,conditional_selected_pair_control=selected_pair_control(music))
    (ROOT/'reports/sound_patterns/paired_cords.json').write_text(json.dumps(out,indent=2),encoding='utf8')
    print(json.dumps(summary,indent=2))
    for r in sorted([r for r in matches if r['corpus']=='historical' and r['timing_exact']],key=lambda r:(-r['events'],-r['holds_also_match']))[:3]:print(json.dumps(r))

if __name__=='__main__':main()
