"""Exploratory, selection-corrected tests of sound hypotheses, without a decoder claim.

Each physical cord run remains a potential verse. Color is a declared instrument
assignment for sonification, not an established ancient meaning. Onsets and holds
are separate. Historical pitches are used only where explicitly transcribed.
"""
from pathlib import Path
from decimal import Decimal
from collections import Counter
import argparse,csv,hashlib,json,itertools,math
import numpy as np
from scipy.stats import rankdata,beta

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/sound_patterns'
TRANSFORMS=('linear','log','reciprocal','rank')
RULES={
 'spacing_to_pitch_level':('gaps','pitch_level',0),
 'spacing_to_pitch_interval_size':('gaps','pitch_interval_size',-1),
 'spacing_to_hold':('gaps','hold',0),
 'turns_to_hold':('turns','hold',0),
 'knot_type_and_turns_to_hold':('type_hold','hold',0),
 'knot_twist_to_pitch_direction':('twist','pitch_direction',-1),
}

def load(path):return json.loads((ROOT/path).read_text(encoding='utf8'))
def canonical_gaps(coords):
    return np.array([float(Decimal(str(b))-Decimal(str(a))) for a,b in zip(coords,coords[1:])])

def units(rows):
    x=np.asarray(rows,float);center=x-x.mean(axis=1,keepdims=True)
    norm=np.linalg.norm(center,axis=1,keepdims=True)
    valid=np.isfinite(x).all(axis=1)&(np.ptp(x,axis=1)>1e-10*np.maximum(1,np.max(np.abs(x),axis=1)))
    return np.divide(center,norm,out=np.zeros_like(center),where=norm>1e-12),valid

def feature_transform(x,method):
    if method=='log':return np.log(x)
    if method=='reciprocal':return 1/x
    if method=='rank':return rankdata(x,axis=1,method='average')
    return x

def pitched_runs(events):
    run=[]
    for event in events:
        if event.get('pitch_midi') is None:
            if run:yield run
            run=[]
        else:run.append(event)
    if run:yield run

def targets(music,n):
    result={}
    for role in ['pitch_level','pitch_interval_size','hold','pitch_direction']:
        values=[];refs=[]
        for part in music:
            runs=[part['events']] if role=='hold' else list(pitched_runs(part['events']))
            for run in runs:
                for start in range(len(run)-n+1):
                    ev=run[start:start+n]
                    y=np.array([e['duration_beats'] if role=='hold' else e['pitch_midi'] for e in ev],float)
                    if role=='pitch_interval_size':y=np.abs(np.diff(y))
                    if role=='pitch_direction':y=np.sign(np.diff(y))
                    values.append(y);refs.append((part,ev))
        if not values:continue
        values=np.asarray(values)
        for metric in ['raw','rank']:
            transformed=rankdata(values,axis=1,method='average') if metric=='rank' else values
            z,valid=units(transformed)
            result[(role,metric)]=(z[valid],np.asarray(refs,dtype=object)[valid].tolist())
    return result

def event_features(seq,lookup):
    rows=[]
    for token in seq['tokens']:
        k=lookup[token]
        typ=k['type'];turns=k['count_or_turns']
        # These are fixed experimental duration weights, not decoded musical values.
        type_hold=1. if typ=='S' else (2. if typ=='E' else (.5*turns if typ in ['L','BL','SP'] else 1.))
        twist={'S':-1.,'Z':1.}.get(k['twist'],float('nan'))
        rows.append((float(turns),max(.25,type_hold),twist))
    return np.asarray(rows)

def evaluate(gaps,features,n,cache,detail=False):
    results=[]
    for rule,(feature,role,offset) in RULES.items():
        width=n+offset
        if feature=='gaps':data=gaps
        else:data=features[:,{'turns':0,'type_hold':1,'twist':2}[feature]]
        if feature=='twist':data=data[1:] # Destination knot signals the next pitch direction.
        if len(data)<width:continue
        window=np.lib.stride_tricks.sliding_window_view(data,width)
        both=np.vstack([window,window[:,::-1]])
        if feature=='twist':
            full_twists=np.lib.stride_tricks.sliding_window_view(features[:,2],n)
            window=full_twists[:,1:]
            both=np.vstack([window,full_twists[:,::-1][:,1:]])
            # Signs are categories here: explicitly enumerate six global S/Z mappings
            # to distinct {down, repeat, up} states. No fitted continuous intercept.
            key=(role,'raw')
            if key not in cache or not len(cache[key][0]):continue
            _,refs=cache[key]
            y=np.array([np.sign(np.diff([e['pitch_midi'] for e in ev])) for p,ev in refs])
            valid=np.isfinite(both).all(axis=1);indices=np.flatnonzero(valid)
            if not len(indices):continue
            best=None
            for s_value,z_value in itertools.permutations([-1,0,1],2):
                predicted=np.where(both[valid]==-1,s_value,z_value)
                agreement=(predicted[:,None,:]==y[None,:,:]).mean(axis=2)
                ri,ci=np.unravel_index(np.argmax(agreement),agreement.shape);source_i=int(indices[ri])
                record=dict(rule=rule,feature=feature,music_feature=role,transform='categorical_direction_mapping',
                            score=float(agreement[ri,ci]),score_kind='fraction_of_pitch_directions_agreeing',
                            correlation=None,twist_mapping={'S':s_value,'Z':z_value},source_start=source_i%len(window),reverse=bool(source_i>=len(window)))
                if detail:
                    part,ev=refs[ci]
                    record.update(song=part['song'],voice=part['voice'],song_source=part['source'],music_events=ev,
                                  feature_values=both[source_i].tolist(),target_values=y[ci].astype(int).tolist(),
                                  measure_start=ev[0]['measure'],measure_end=ev[-1]['measure'])
                if best is None or record['score']>best['score']:best=record
            results.append(best);continue
        methods=('linear','rank') if feature=='twist' else TRANSFORMS
        best=None
        for method in methods:
            key=(role,'rank' if method=='rank' else 'raw')
            if key not in cache or not len(cache[key][0]):continue
            with np.errstate(divide='ignore',invalid='ignore'):
                z,valid=units(feature_transform(both,method))
            if not valid.any():continue
            indices=np.flatnonzero(valid);z=z[valid]
            target,refs=cache[key]
            corr=np.clip(z@target.T,-1,1)
            ri,ci=np.unravel_index(np.argmax(np.abs(corr)),corr.shape)
            score=float(abs(corr[ri,ci]));source_i=int(indices[ri]);reverse=source_i>=len(window)
            record=dict(rule=rule,feature=feature,music_feature=role,transform=method,score=score,
                        correlation=float(corr[ri,ci]),score_kind='absolute_correlation',source_start=source_i%len(window),reverse=bool(reverse))
            if detail:
                part,ev=refs[ci]
                record.update(song=part['song'],voice=part['voice'],song_source=part['source'],music_events=ev,
                              feature_values=both[source_i].tolist(),target_values=([e['duration_beats'] for e in ev] if role=='hold' else ([e['pitch_midi'] for e in ev] if role=='pitch_level' else (np.abs(np.diff([e['pitch_midi'] for e in ev])).tolist() if role=='pitch_interval_size' else np.sign(np.diff([e['pitch_midi'] for e in ev])).tolist()))),
                              measure_start=ev[0]['measure'],measure_end=ev[-1]['measure'])
            if best is None or score>best['score']+1e-12:best=record
        if best is not None:results.append(best)
    return sorted(results,key=lambda r:r['score'],reverse=True)

def unique_permutations(items):
    counts=Counter(items);keys=list(counts);path=[]
    def visit():
        if len(path)==len(items):yield tuple(path);return
        for key in keys:
            if counts[key]:
                counts[key]-=1;path.append(key);yield from visit();path.pop();counts[key]+=1
    yield from visit()

def permutation_count(items):
    return math.factorial(len(items))//math.prod(math.factorial(c) for c in Counter(items).values())

def bundles(gaps,features,block_size):
    # Preserve gap/turn/type/twist association. The final knot is conditioned on.
    # Strings make unknown twist a stable categorical label, rather than NaN != NaN.
    rows=[(float(g),float(f[0]),float(f[1]),'U' if not np.isfinite(f[2]) else str(int(f[2]))) for g,f in zip(gaps,features[:-1])]
    return [tuple(rows[i:i+block_size]) for i in range(0,len(rows),block_size)]

def unpack(order,last):
    rows=[r for block in order for r in block]
    gaps=np.array([r[0] for r in rows]);features=np.array([[r[1],r[2],np.nan if r[3]=='U' else float(r[3])] for r in rows]+[last.tolist()])
    return gaps,features

def null_test(gaps,features,n,cache,observed,block_size,seed,family,budget=65535,exact_cap=5040,estimate_draws=0):
    items=bundles(gaps,features,block_size);total=permutation_count(items);rng=np.random.default_rng(seed)
    exact=total<=exact_cap;draws=total if exact else (estimate_draws or budget)
    hits=0;used=0;stopped=False;scores=[]
    iterator=unique_permutations(items) if exact else (tuple(items[int(i)] for i in rng.permutation(len(items))) for _ in range(draws))
    for order in iterator:
        g,f=unpack(order,features[-1]);r=evaluate(g,f,n,cache)
        score=r[0]['score'] if r else 0.
        hits+=score>=observed-1e-10;used+=1
        if estimate_draws:scores.append(score)
        # This is deterministic futility relative to a predeclared fixed-budget test,
        # not optional stopping of a p-value estimate. Return 1, never hits/used, on stop.
        if not exact and not estimate_draws and (hits+1)/(budget+1)>.05/family:
            stopped=True;break
    p=hits/used if exact else (1. if stopped else (hits+1)/(used+1))
    ci=None if exact else [float(beta.ppf(.025,hits,used-hits+1)) if hits else 0.,float(beta.ppf(.975,hits+1,used-hits)) if hits<used else 1.]
    return dict(block_size=block_size,method='exact_joint_bundle_permutation' if exact else ('conservative_futility_screen' if stopped else 'fixed_budget_monte_carlo'),
                p_conservative=float(p),exact=exact,possible_orders=total,draws_used=used,exceedances=int(hits),fixed_budget=budget,
                fixed_budget_p_lower_bound=(hits+1)/(budget+1) if stopped else None,
                binomial_95_interval=None if stopped else ci,seed=seed,
                scores=scores if estimate_draws else None)

def main(detail_draws=1999):
    OUT.mkdir(parents=True,exist_ok=True)
    music=load('data/processed/music.json');seqs=[s for s in load('data/processed/sequences.json') if s['kind']=='individual_knot']
    kh={k['id']:k for k in load('data/processed/khipus.json')}
    cache={n:targets(music,n) for n in [4,8]}
    tasks=[(s,n) for s in seqs for n in [4,8] if len(s['coordinates'])>=n]
    # Count all hypotheses even when constant/unknown features make a task untestable.
    previous=load('reports/summary.json')['tests'];family=previous+len(tasks)
    results=[]
    for index,(s,n) in enumerate(tasks):
        cord=next(c for c in kh[s['khipu']]['cords'] if c['id']==s['cord'])
        lookup={k['raw']:k for k in cord['knots']};g=canonical_gaps(s['coordinates']);f=event_features(s,lookup)
        choices=evaluate(g,f,n,cache[n],True)
        seed=int.from_bytes(hashlib.sha256(f"sound-v2:{s['id']}:{n}".encode()).digest()[:4],'big')
        if choices:
            obs=choices[0]['score']
            nulls=[null_test(g,f,n,cache[n],obs,b,seed+b,family) for b in [1,2,3]]
            p=max(t['p_conservative'] for t in nulls)
        else:nulls=[];p=1.
        results.append(dict(sequence_id=s['id'],khipu=s['khipu'],alias=s['alias'],cord=s['cord'],source=s['source'],source_row=s['row'],
                            coordinates_cm=s['coordinates'],source_tokens=s['tokens'],event_ids=s['event_ids'],note_count=n,color=s['color'],
                            winner=choices[0] if choices else None,best_by_rule=choices,nulls=nulls,p_robust_conservative=p,
                            p_bonferroni=min(1,p*family),family_tests=family,significant=p*family<=.05,
                            conclusion='exploratory pattern only; source and sound rules are not a decoded ancient score'))
        if (index+1)%25==0:print(f'{index+1}/{len(tasks)} sound-pattern tests',flush=True)
    results.sort(key=lambda r:(-r['note_count'],-(r['winner']['score'] if r['winner'] else -1)))
    # Fixed-size quantitative null estimates for the seven longest physical runs.
    details=[]
    for r in results:
        if r['note_count']<8 or not r['winner']:continue
        s=next(s for s in seqs if s['id']==r['sequence_id']);cord=next(c for c in kh[s['khipu']]['cords'] if c['id']==s['cord'])
        f=event_features(s,{k['raw']:k for k in cord['knots']});g=canonical_gaps(s['coordinates'])
        tests=[null_test(g,f,8,cache[8],r['winner']['score'],b,9912026+b,family,estimate_draws=detail_draws) for b in [1,2,3]]
        details.append(dict(sequence_id=s['id'],note_count=8,nulls=tests))
    summary=dict(tests=len(tasks),family_tests=family,previous_timing_tests=previous,music_works=sorted(set(p['song'] for p in music)),
                 pitched_note_events=sum(e.get('pitch_midi') is not None for p in music for e in p['events']),
                 primary_eight_note_tests=sum(r['note_count']==8 for r in results),significant=sum(r['significant'] for r in results),
                 rules=RULES,transforms=TRANSFORMS,
                 caveats=['Pitches exist only for measures 1–6 of the Hanacpachap modern edition; other works contribute note-hold durations only.',
                          'A correlation match is a shape resemblance, not a decoded pitch scale or reconstructed song.',
                          'A cord is treated as an independent possible verse; no cross-cord concatenation was fitted.',
                          'Color is used for declared sonification instruments, not accepted as a historically established voice label.',
                          'Joint block nulls preserve local gap/type/turn/twist patterns. Short sequences offer few distinct block orders, limiting power.',
                          'Futility stopping reports conservative p=1, not an optional-stopping estimate; the fixed-budget lower bound rules out rejection.',
                          'The full twenty-score transcription is not complete. This is a user-requested pattern check before that work continues.'])
    for name,data in [('matches',results),('null_details',details),('summary',summary)]:
        (OUT/f'{name}.json').write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf8')
    with (OUT/'matches.csv').open('w',newline='',encoding='utf8') as stream:
        fields=['sequence_id','khipu','alias','cord','note_count','rule','score','song','voice','measure_start','measure_end','p_robust_conservative','p_bonferroni','family_tests']
        wr=csv.DictWriter(stream,fieldnames=fields);wr.writeheader()
        for r in results:
            row={k:r.get(k) for k in fields};row.update({k:(r['winner'] or {}).get(k) for k in ['rule','score','song','voice','measure_start','measure_end']});wr.writerow(row)
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--detail-draws',type=int,default=1999);args=parser.parse_args();main(args.detail_draws)
