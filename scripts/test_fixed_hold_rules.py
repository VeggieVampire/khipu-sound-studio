"""Exact ratio tests with declared rules; no fitted per-note values or audio.

These are descriptive searches, not independent significance tests. Unknown
groups break individual-knot runs. Group-count hypotheses stay separate.
"""
import json
from fractions import Fraction
from pathlib import Path
from collections import defaultdict

ROOT=Path(__file__).resolve().parents[1]
RULES=['long_turns','double_long_only','figure_eight_double','single_knot_group_count']

def signature(values):
    values=[Fraction(str(v)) for v in values]
    return tuple(v/values[0] for v in values)

def weights(knots,rule):
    if rule=='long_turns':return [k['count_or_turns'] if k['type']=='L' else 1 for k in knots]
    if rule=='double_long_only':return [2 if k['type']=='L' and k['count_or_turns']==2 else 1 for k in knots]
    if rule=='figure_eight_double':return [2 if k['type']=='E' else 1 for k in knots]
    return [k['count_or_turns'] if k['type']=='S' else 1 for k in knots]

def target_index(parts,n):
    index=defaultdict(list)
    for part in parts:
        for i in range(len(part['events'])-n+1):
            events=part['events'][i:i+n]; values=[e['duration_beats'] for e in events]
            if min(values)<=0:continue
            index[signature(values)].append(dict(song=part['song'],voice=part['voice'],start=events[0]['measure'],end=events[-1]['measure'],durations=values))
    return index

def main():
    kh=json.loads((ROOT/'data/processed/khipus.json').read_text())
    seq=json.loads((ROOT/'data/processed/sequences.json').read_text())
    music=json.loads((ROOT/'data/processed/music.json').read_text())
    controls=json.loads((ROOT/'data/processed/unrelated_music.json').read_text())
    cords={(k['id'],c['id']):c for k in kh for c in k['cords']}
    runs=[]
    for s in seq:
        if s['kind']!='individual_knot':continue
        lookup={k['raw']:k for k in cords[s['khipu'],s['cord']]['knots']}
        runs.append(dict(khipu=s['khipu'],cord=s['cord'],row=s['row'],tier='individual_knots',knots=[lookup[t] for t in s['tokens']]))
    for k in kh:
        for c in k['cords']:
            run=[]
            for token in c['knots']+[{}]:
                good=token.get('type') in ['S','L','E','BL','SP','TF'] and token.get('count_or_turns',0)>0 and token.get('position_cm',0)>0
                if not good or (run and token['position_cm']<=run[-1]['position_cm']):
                    if len(run)>=4:runs.append(dict(khipu=k['id'],cord=c['id'],row=c['source_row'],tier='group_tokens',knots=run))
                    run=[]
                if good:run.append(token)
    summary=[];examples=[]
    for n in [8,4]:
        targets=target_index(music,n); unrelated=target_index(controls,n)
        for rule in RULES:
            tier='group_tokens' if rule=='single_knot_group_count' else 'individual_knots'
            stats=dict(events=n,rule=rule,tier=tier,nonconstant_source_windows=0,matching_source_windows=0,bach_matching_source_windows=0)
            matched_khipus=set(); control_khipus=set()
            for run in runs:
                if run['tier']!=tier:continue
                for start in range(len(run['knots'])-n+1):
                    knots=run['knots'][start:start+n]; x=weights(knots,rule)
                    if len(set(x))<2:continue
                    stats['nonconstant_source_windows']+=1
                    found=False; other=False
                    for reverse in [False,True]:
                        xx=x[::-1] if reverse else x
                        for inverse in [False,True]:
                            vals=[Fraction(1,v) for v in xx] if inverse else xx
                            sig=signature(vals)
                            if sig in unrelated:other=True
                            if sig not in targets:continue
                            found=True
                            # Keep every source/mapping, one representative target.
                            target=targets[sig][0]
                            examples.append(dict(khipu=run['khipu'],cord=run['cord'],row=run['row'],events=n,rule=rule,tier=tier,start=start,
                                                 tokens=[t['raw'] for t in (knots[::-1] if reverse else knots)],reverse=reverse,inverse=inverse,
                                                 raw_weights=xx,ratio_values=[str(v) for v in vals],target=target,
                                                 scale_beats_per_weight=str(Fraction(str(target['durations'][0]))/vals[0]),target_windows=len(targets[sig])))
                    if found:stats['matching_source_windows']+=1;matched_khipus.add(run['khipu'])
                    if other:stats['bach_matching_source_windows']+=1;control_khipus.add(run['khipu'])
            stats.update(matching_khipus=sorted(matched_khipus),bach_matching_khipus=sorted(control_khipus),distinct_historical_patterns=len(targets),distinct_bach_patterns=len(unrelated))
            summary.append(stats)
    output=dict(rules=dict(long_turns='L has its recorded turn count; all other individual knot types=1',double_long_only='two-turn L=2, other individual knots=1',figure_eight_double='E=2, other individual knots=1; E is a knot-type label, not two separate knots',single_knot_group_count='S group uses recorded number of knots, other groups=1; each group is a cue, not a resolved note'),
                method='Exact proportional duration values; one global positive scale per comparison. Both source readings and count/reciprocal-count rules. Constant sequences excluded. Eight-event and shorter four-event results separate.',
                limitations='Exploratory reuse of existing excerpts; Bach search spaces differ, so control counts are descriptive. Matches do not establish an encoding. Group-internal positions and individual note durations remain unknown. No new inferential p-values.',summary=summary,matches=examples)
    (ROOT/'reports/sound_patterns/fixed_hold_rules.json').write_text(json.dumps(output,indent=2),encoding='utf8')
    print(json.dumps(summary,indent=2))
    print('Example matches:',json.dumps(examples[:4],indent=2))

if __name__=='__main__':main()
