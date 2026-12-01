"""Search two previously selected motifs with their mappings held fixed.

Individual-knot runs and exploratory knot-group tokens are separate evidence.
No unknown twist is crossed; no cords are joined. No audio is generated.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = [
    dict(id='repeat_then_rise', original='KH0671', mapping={'S':0,'Z':1}, target=[1,0,0,0,0,0,1]),
    dict(id='alternating_repeat_fall', original='KH0679', mapping={'S':-1,'Z':0}, target=[0,-1,0,-1,0,-1,0]),
]

def scan(twists, metadata, results, counts):
    for reverse in [False, True]:
        ordered = list(reversed(twists)) if reverse else twists
        for start in range(len(ordered)-7):
            window = ordered[start:start+8]
            if any(t not in ['S','Z'] for t in window):
                continue
            counts['eight_event_windows'] += 1
            for pattern in PATTERNS:
                # First knot initializes a note; destination knots label changes.
                predicted = [pattern['mapping'][t] for t in window[1:]]
                agreement = sum(a == b for a,b in zip(predicted,pattern['target']))
                if agreement >= 6:
                    results.append(dict(**metadata, pattern=pattern['id'], original=pattern['original'],
                                        reverse=reverse, start_in_reading=start, twists=window,
                                        mapped=predicted, target=pattern['target'], matching_transitions=agreement,
                                        mapping=pattern['mapping'], exact=agreement==7))

def main():
    khipus = json.loads((ROOT/'data/processed/khipus.json').read_text())
    sequences = json.loads((ROOT/'data/processed/sequences.json').read_text())
    lookup = {(k['id'],c['id']):c for k in khipus for c in k['cords']}
    results=[]; counts={'khipus_in_archive':len(khipus),'individual_runs':0,'eight_event_windows':0}
    for seq in sequences:
        if seq['kind'] != 'individual_knot':continue
        counts['individual_runs'] += 1
        knots={k['raw']:k for k in lookup[seq['khipu'],seq['cord']]['knots']}
        scan([knots[t]['twist'] for t in seq['tokens']],
             dict(khipu=seq['khipu'],cord=seq['cord'],source=seq['source'],row=seq['row'],tier='individual_knots',sequence_id=seq['id']),results,counts)
    individual_windows=counts['eight_event_windows']
    for kh in khipus:
        for cord in kh['cords']:
            # This supplementary hypothesis treats a recorded group as one touch
            # cue. A multi-knot token is never expanded into invented individuals.
            scan([k['twist'] for k in cord['knots']],
                 dict(khipu=kh['id'],cord=cord['id'],source=f"data/raw/fieldguide/{kh['id']}.xlsx",
                      row=cord['source_row'],tier='recorded_group_tokens'),results,counts)
    summary=dict(**counts, individual_windows=individual_windows,
                 group_windows=counts['eight_event_windows']-individual_windows,
                 caveat='Mappings and target patterns are fixed, but were discovered on this same archive. Group tokens can contain multiple knots and are not individual-note evidence. Forward and reverse windows overlap; counts are descriptive, not independent tests.')
    for tier in ['individual_knots','recorded_group_tokens']:
        summary[tier]={}
        for pattern in PATTERNS:
            exact=[r for r in results if r['tier']==tier and r['pattern']==pattern['id'] and r['exact'] and r['khipu']!=pattern['original']]
            summary[tier][pattern['id']]=dict(other_khipus=sorted({r['khipu'] for r in exact}),exact_windows=len(exact))
    out=ROOT/'reports/sound_patterns/fixed_twist_patterns.json'
    out.write_text(json.dumps(dict(summary=summary,patterns=PATTERNS,matches=results),indent=2),encoding='utf8')
    print(json.dumps(summary,indent=2))
    print('EXAMPLES')
    for tier in ['individual_knots','recorded_group_tokens']:
        for pattern in PATTERNS:
            examples=[r for r in results if r['tier']==tier and r['pattern']==pattern['id'] and r['exact'] and r['khipu']!=pattern['original']]
            for r in examples[:3]:print(json.dumps(r))

if __name__=='__main__':main()
