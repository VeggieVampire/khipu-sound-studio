"""Test changes BETWEEN knot twists against changes BETWEEN musical notes.

Distinct from treating the destination twist as an independent direction cue.
No unknown twists or pitches are bridged. Individual-knot runs only.
"""
import itertools,json,math
from collections import Counter
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]

def changes(twists):
    return np.diff([{'S':0,'Z':1}[t] for t in twists])

def permutations(items):
    counts=Counter(items);keys=list(counts);path=[]
    def visit():
        if len(path)==len(items):yield tuple(path);return
        for k in keys:
            if counts[k]:
                counts[k]-=1;path.append(k);yield from visit();path.pop();counts[k]+=1
    yield from visit()

def music_windows(parts,n):
    out=[]
    for part in parts:
        for start in range(len(part['events'])-n+1):
            ev=part['events'][start:start+n]
            if any(e.get('pitch_midi') is None for e in ev):continue
            pitches=[e['pitch_midi'] for e in ev]
            out.append(dict(song=part['song'],voice=part['voice'],start_measure=ev[0]['measure'],end_measure=ev[-1]['measure'],pitches=pitches,
                            directions=np.sign(np.diff(pitches)).astype(int).tolist()))
    return out

def evaluate(twists,n,targets,detail=False):
    best={}
    y=np.array([t['directions'] for t in targets])
    for start in range(len(twists)-n+1):
        for reverse in [False,True]:
            window=twists[start:start+n]
            if reverse:window=window[::-1]
            d=changes(window)
            for model in ['change_means_change','S_low_Z_high','S_high_Z_low']:
                predicted=(d!=0).astype(int) if model=='change_means_change' else d*(1 if model=='S_low_Z_high' else -1)
                actual=(y!=0).astype(int) if model=='change_means_change' else y
                agreements=(predicted==actual).sum(axis=1)
                # Retain the first example for reproducibility; don't prefer a
                # target window according to untested physical features.
                index=int(np.argmax(agreements));hits=int(agreements[index])
                if model not in best or hits>best[model]['hits']:
                    best[model]=dict(hits=hits,transitions=n-1)
                    if detail:best[model].update(start=start,reverse=reverse,twists=window,predicted=predicted.tolist(),target=targets[index],target_values=actual[index].tolist())
    return best

def main():
    kh=json.loads((ROOT/'data/processed/khipus.json').read_text())
    seq=json.loads((ROOT/'data/processed/sequences.json').read_text())
    music=json.loads((ROOT/'data/processed/music.json').read_text())
    control=json.loads((ROOT/'data/processed/unrelated_music.json').read_text())
    cords={(k['id'],c['id']):c for k in kh for c in k['cords']}
    tasks=[]
    for s in seq:
        if s['kind']!='individual_knot':continue
        lookup={k['raw']:k for k in cords[s['khipu'],s['cord']]['knots']}
        segment=[];start=0
        for i,token in enumerate(s['tokens']+[None]):
            twist=lookup[token]['twist'] if token else None
            if twist not in ['S','Z']:
                if len(segment)>=4:
                    for n in [8,4]:
                        if len(segment)>=n:tasks.append((s,start,segment,n))
                segment=[];start=i+1
            else:segment.append(twist)
    caches={n:music_windows(music,n) for n in [4,8]}
    controls={n:music_windows(control,n) for n in [4,8]}
    family=1761+len(tasks);results=[]
    for s,start,twists,n in tasks:
        best=evaluate(twists,n,caches[n],True)
        observed=max(v['hits'] for v in best.values());nulls=[]
        for block in [1,2,3]:
            items=[tuple(twists[i:i+block]) for i in range(0,len(twists),block)]
            total=math.factorial(len(items))//math.prod(math.factorial(v) for v in Counter(items).values())
            assert total<=100000, 'Require an explicit Monte Carlo protocol for larger order spaces'
            hits=0
            for order in permutations(items):
                shuffled=[t for bundle in order for t in bundle]
                score=max(v['hits'] for v in evaluate(shuffled,n,caches[n]).values())
                hits+=score>=observed
            nulls.append(dict(block=block,orders=total,at_least_observed=hits,p=hits/total))
        results.append(dict(sequence_id=s['id'],khipu=s['khipu'],cord=s['cord'],source=s['source'],row=s['row'],segment_start=start,
                            events=n,twists=twists,best_by_rule=best,control_best_by_rule=evaluate(twists,n,controls[n],True),
                            nulls=nulls,corrected_p=min(1,max(t['p'] for t in nulls)*family)))
    summary=dict(tasks=len(tasks),family_tests=family,
                 eight_event_tests=sum(r['events']==8 for r in results),four_event_tests=sum(r['events']==4 for r in results),
                 exact_eight_change_matches=sum(r['events']==8 and r['best_by_rule']['change_means_change']['hits']==7 for r in results),
                 exact_four_change_matches=sum(r['events']==4 and r['best_by_rule']['change_means_change']['hits']==3 for r in results),
                 significant=sum(r['corrected_p']<=.05 for r in results))
    output=dict(summary=summary,method='A twist change predicts a pitch change, unchanged twist predicts repeat. Stronger directional alternatives globally assign S lower/Z higher or the reverse. Source windows, readings, all three rules and all music windows are re-searched inside every exact order/block null. Bonferroni includes 1761 previous comparison units and all new tasks.',
                caveats='Exploratory reused data, limited transcribed pitches. Nulls condition on the measured S/Z inventory; block tests have little resolution. Same twist can match a constant musical passage, which is weak evidence. No knot-group expansion or cord joining. No new audio.',results=results)
    (ROOT/'reports/sound_patterns/twist_changes.json').write_text(json.dumps(output,indent=2),encoding='utf8')
    print(json.dumps(summary,indent=2))
    for r in results:
        if r['events']==8:print(json.dumps(r))

if __name__=='__main__':main()
