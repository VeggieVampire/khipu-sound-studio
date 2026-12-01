"""Fixed complementary-cord experiment with archive-wide selection controls.

Primary: exact relative timing and S->Z DOWN, Z->S UP, same->repeat.
Two adjacency definitions are labeled, never chosen separately per match.
Unknown knots are not expanded. Nonconstant melodies are the inferential target;
constant-note matches are retained separately as uninformative descriptions.
"""
import argparse,csv,hashlib,itertools,json,math
from collections import defaultdict,Counter
from fractions import Fraction as F
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/fixed_complementary'
SIZES=range(4,14)
ACCOUNTING={'UR063','UR064','UR066','UR067','UR068','UR073'}

def load(name):return json.loads((ROOT/name).read_text(encoding='utf8'))
def ratio(x):return tuple(v/x[0] for v in x)
def direction(twists):
    if any(t not in ['S','Z'] for t in twists):return None
    return tuple((a=='Z')-(b=='Z') for a,b in zip(twists,twists[1:]))
def sign(x):return (x>0)-(x<0)
def target_index(parts):
    result=defaultdict(list);windows=Counter()
    for part in parts:
        for n in SIZES:
            for i in range(len(part['events'])-n+1):
                ev=part['events'][i:i+n]
                if any(e.get('pitch_midi') is None for e in ev):continue
                pitch=[e['pitch_midi'] for e in ev]
                times=[F(str(e['onset_beats'])) for e in ev]
                gaps=[b-a for a,b in zip(times,times[1:])]
                if min(gaps)<=0:continue
                dirs=tuple(sign(b-a) for a,b in zip(pitch,pitch[1:]))
                rec=dict(part_id=part['id'],song=part['song'],voice=part['voice'],source=part['source'],start_index=i,
                         event_count=n,events=ev,pitches=pitch,directions=dirs,onset_gaps_beats=list(map(str,gaps)),
                         informative=any(dirs))
                result[n,dirs,ratio(gaps)].append(rec)
                windows[f'{n}:'+('nonconstant' if any(dirs) else 'constant')]+=1
    return result,dict(windows)

def source_features(run):
    result=defaultdict(list)
    for n in SIZES:
        for start in range(len(run['attrs'])-n+1):
            attrs=run['attrs'][start:start+n];gaps=run['gaps'][start:start+n-1]
            for rev in [False,True]:
                aa=attrs[::-1] if rev else attrs
                gg=gaps[::-1] if rev else gaps
                result[n].append(dict(start=start,reverse=rev,attrs=aa,gaps=gg,signature=ratio(gg),
                                      directions=direction([a['twist'] for a in aa]),run_id=run['id']))
    return result

def evaluate_pair(pair,features,index,details=False):
    informative=[];constant=[];best=0
    for timing,pitch in [(pair['a_key'],pair['b_key']),(pair['b_key'],pair['a_key'])]:
        for tr in features.get(timing,[]):
            for pr in features.get(pitch,[]):
                for n in set(tr)&set(pr):
                    for t,p in itertools.product(tr[n],pr[n]):
                        dirs=p['directions']
                        if dirs is None:continue
                        targets=index.get((n,dirs,t['signature']),[])
                        if not targets:continue
                        if any(dirs):best=max(best,n)
                        if not details:continue
                        for target in targets:
                            row=dict(pair_id=pair['pair_id'],khipu=pair['khipu'],adjacency=pair['adjacency'],timing_cord=timing[1],pitch_cord=pitch[1],
                                     event_count=n,timing_run=t['run_id'],pitch_run=p['run_id'],timing_start=t['start'],pitch_start=p['start'],
                                     timing_reverse=t['reverse'],pitch_reverse=p['reverse'],physical_gaps_cm=list(map(str,t['gaps'])),
                                     pitch_twists=[a['twist'] for a in p['attrs']],predicted_directions=dirs,
                                     beats_per_cm=str(F(target['onset_gaps_beats'][0])/t['gaps'][0]),target=target)
                            row['magnitude_tests']=magnitude_tests(t,p,target)
                            (informative if any(dirs) else constant).append(row)
    return best,informative,constant

def magnitude_tests(t,p,target):
    actual=[abs(b-a) for a,b in zip(target['pitches'],target['pitches'][1:])]
    changed=[i for i,v in enumerate(actual) if v]
    if len(changed)<2:return dict(status='fewer than two changes; cannot test a magnitude relation')
    def weight(a):return F(a['count_or_turns'] if a['type'] in ['L','BL','SP'] else 1)
    pc=list(map(weight,p['attrs']));tc=list(map(weight,t['attrs']))
    candidates=dict(pitch_destination_count=pc[1:],pitch_source_count=pc[:-1],
                    timing_destination_count=tc[1:],timing_source_count=tc[:-1],
                    pitch_count_difference=[abs(b-a) for a,b in zip(pc,pc[1:])])
    def type_weight(a):
        return F(2) if a['type']=='E' else (F(a['count_or_turns'],2) if a['type'] in ['L','BL','SP'] else F(1))
    candidates['previously_declared_type_weight']=[type_weight(a) for a in p['attrs'][1:]]
    tests=[]
    for name,values in candidates.items():
        for inverse in [False,True]:
            x=[values[i] for i in changed];y=[F(actual[i]) for i in changed]
            if min(x)<=0:continue
            if inverse:x=[1/v for v in x]
            scale=y[0]/x[0]
            tests.append(dict(feature=name,inverse=inverse,weights=list(map(str,x)),semitones=list(map(int,y)),
                              exact_one_scale=all(scale*a==b for a,b in zip(x,y)),scale=str(scale)))
    return dict(status='descriptive per-comparison global scale; not an independently learned magnitude decoder',tests=tests)

def statistics(pairs,features,index,accounting):
    lengths=[];khipus=set();cohort=[];siblings=[];table=[]
    for pair in pairs:
        n,_,_=evaluate_pair(pair,features,index)
        if n:lengths.append(n);khipus.add(pair['khipu'])
        if n and 'adjacent_siblings' in pair['adjacency']:siblings.append(n)
        if n and 'adjacent_source_rows' in pair['adjacency']:table.append(n)
        if pair['khipu'] in accounting:cohort.append(n)
    return dict(longest=max(lengths or [0]),matching_pairs=len(lengths),matching_khipus=len(khipus),
                accounting_matching_pairs=sum(v>0 for v in cohort),sibling_matching_pairs=len(siblings),source_row_matching_pairs=len(table))

def permute_run(run,rng,block):
    # Shuffle joint (gap, knot type/count/twist) bundles. The last knot is held
    # fixed. Span, counts and feature associations are preserved, also blocks.
    rows=list(zip(run['gaps'],run['attrs'][:-1]));blocks=[rows[i:i+block] for i in range(0,len(rows),block)]
    order=rng.permutation(len(blocks));rows=[row for i in order for row in blocks[int(i)]]
    return dict(id=run['id'],gaps=[r[0] for r in rows],attrs=[r[1] for r in rows]+[run['attrs'][-1]])

def main(draws=1999):
    OUT.mkdir(parents=True,exist_ok=True)
    khipus=load('data/processed/khipus.json');seqs=load('data/processed/sequences.json')
    music=load('data/processed/music.json');bach=load('data/processed/unrelated_music.json')
    accounting={k['id'] for k in khipus if k['metadata'].get('Aliases') in ACCOUNTING}
    cord_counts=Counter((k['id'],c['id']) for k in khipus for c in k['cords'])
    ambiguous={key for key,value in cord_counts.items() if value>1}
    cords={(k['id'],c['id']):c for k in khipus for c in k['cords']}
    runs=defaultdict(list)
    for s in seqs:
        if s['kind']!='individual_knot' or len(s['tokens'])<4:continue
        if (s['khipu'],s['cord']) in ambiguous:continue
        lookup={a['raw']:a for a in cords[s['khipu'],s['cord']]['knots']}
        coords=[F(str(v)) for v in s['coordinates']]
        runs[s['khipu'],s['cord']].append(dict(id=s['id'],gaps=[b-a for a,b in zip(coords,coords[1:])],attrs=[lookup[t] for t in s['tokens']]))
    features={key:[source_features(run) for run in rr] for key,rr in runs.items()}
    pairs=[]
    for k in khipus:
        neighbors={};parents=defaultdict(list)
        for c in k['cords']:parents[c['parent']].append(c)
        for mode,lists in [('adjacent_siblings',parents.values()),('adjacent_source_rows',[k['cords']])]:
            for rows in lists:
                for a,b in zip(rows,rows[1:]):neighbors.setdefault((a['id'],b['id']),[]).append(mode)
        for (a,b),modes in neighbors.items():
            pairs.append(dict(pair_id=f"{k['id']}:{a}+{b}",khipu=k['id'],a=a,b=b,a_key=(k['id'],a),b_key=(k['id'],b),adjacency=modes,
                              eligible=bool(runs.get((k['id'],a))) and bool(runs.get((k['id'],b)))))
    index,target_counts=target_index(music);other,other_counts=target_index(bach)
    eligible=[p for p in pairs if p['eligible']]
    matches=[];constant=[];audit=[];control_matches=[]
    for pair in pairs:
        best,mm,cc=evaluate_pair(pair,features,index,True) if pair['eligible'] else (0,[],[])
        ob,om,oc=evaluate_pair(pair,features,other,True) if pair['eligible'] else (0,[],[])
        matches.extend(mm);constant.extend(cc);control_matches.extend(om)
        def maxrun(key):
            cord=cords[key];length=cord['length_cm'];best=0;current=0;previous=None
            for knot in cord['knots']:
                pos=knot.get('position_cm')
                good=knot['eligible'] and (length is None or length<=0 or pos<=length)
                if not good or (previous is not None and pos<=previous):current=0
                if good:current+=1
                best=max(best,current);previous=pos if good else None
            return best
        known=any(f['directions'] is not None and any(f['directions']) for key in [pair['a_key'],pair['b_key']] for run in features.get(key,[]) for windows in run.values() for f in windows)
        reason='matched' if best else ('no exact joint timing/direction match' if pair['eligible'] and known else ('no known nonconstant knot-twist window' if pair['eligible'] else 'one or both cords lack four individually located consecutive knots'))
        audit.append(dict(pair_id=pair['pair_id'],khipu=pair['khipu'],cord_a=pair['a'],cord_b=pair['b'],adjacency=';'.join(pair['adjacency']),eligible=pair['eligible'],
                          cord_a_max_resolved_run=maxrun(pair['a_key']),cord_b_max_resolved_run=maxrun(pair['b_key']),longest_historical=best,longest_bach=ob,
                          failure_or_result=reason,accounting_cohort=pair['khipu'] in accounting))
    observed=statistics(eligible,features,index,accounting)
    unrelated=statistics(eligible,features,other,accounting)
    # Remove pairs that can NEVER supply a known nonconstant pitch window under
    # a count-preserving permutation (all S, all Z, all unknown). This is only a
    # computational optimization; observed statistics still use every pair.
    def may_change(key):
        return any(any(a['twist']=='S' for a in run['attrs']) and any(a['twist']=='Z' for a in run['attrs']) for run in runs.get(key,[]))
    null_pairs=[p for p in eligible if may_change(p['a_key']) or may_change(p['b_key'])]
    null_keys=sorted({key for p in null_pairs for key in [p['a_key'],p['b_key']]})
    nulls=[]
    for block in [1,2,3]:
        rng=np.random.default_rng(20261201+block);values=[]
        for draw in range(draws):
            randomized={key:[source_features(permute_run(run,rng,block)) for run in runs[key]] for key in null_keys}
            values.append(statistics(null_pairs,randomized,index,accounting))
            if (draw+1)%250==0:print(f'block {block}: {draw+1}/{draws}',flush=True)
        ps={name:(1+sum(v[name]>=observed[name] for v in values))/(draws+1) for name in ['longest','matching_pairs','matching_khipus','sibling_matching_pairs','source_row_matching_pairs']}
        nulls.append(dict(block=block,draws=draws,seed=20261201+block,p_values=ps,statistics=values))
    # Comparable target-opportunity diagnostic: sample Bach windows to the same
    # count as historical windows independently at each length. Descriptive only.
    rng=np.random.default_rng(20261207);by_n=defaultdict(list)
    for key,values in other.items():
        if any(key[1]):by_n[key[0]].extend((key,v) for v in values)
    balanced=[]
    for draw in range(999):
        sample=defaultdict(list)
        for n in SIZES:
            pool=by_n[n];needed=target_counts.get(f'{n}:nonconstant',0)
            if not pool or not needed:continue
            for i in rng.choice(len(pool),min(needed,len(pool)),replace=False):
                key,value=pool[int(i)];sample[key].append(value)
        balanced.append(statistics(eligible,features,sample,accounting))
    kh0360=next(k for k in khipus if k['id']=='KH0360')
    neighbors=[c for c in kh0360['cords'] if c['id'] in ['p47','p48','p49','p50','p51','p52']]
    summary=dict(khipus=len(khipus),cords=sum(len(k['cords']) for k in khipus),unique_cord_labels=len(cords),
                 ambiguous_cord_labels=[list(key) for key in sorted(ambiguous)],all_adjacent_pairs=len(pairs),eligible_pairs=len(eligible),
                 eligible_khipus=len({p['khipu'] for p in eligible}),nonconstant_null_pairs=len(null_pairs),observed=observed,bach=unrelated,
                 exact_historical_match_records=len(matches),constant_note_match_records=len(constant),
                 historical_target_windows=target_counts,bach_target_windows=other_counts,
                 accounting_khipus=sorted(accounting),accounting_eligible_pairs=sum(p['khipu'] in accounting for p in eligible),
                 robust_p={key:max(n['p_values'][key] for n in nulls) for key in ['longest','matching_pairs','matching_khipus','sibling_matching_pairs','source_row_matching_pairs']},
                 full_twenty_score_transcription_complete=False)
    config=dict(rules=['physical spacing -> relative onset timing, exact one global positive scale','S->Z descending, Z->S ascending, same twist repeated',
                       'cord twist and knot twist are different variables; pitch rule uses successive recorded KNOT twists',
                       'primary adjacent siblings in source order; consecutive table rows also audited as labeled sensitivity',
                       'both complementary roles, both readings, all source and music windows, lengths 4 through 13; unknown positions/twists/pitches never imputed'],
                null_protocol=f'{draws} preset draws for each of blocks 1,2,3. Joint physical-gap/knot-feature bundle permutations within each run; final knot fixed. Preserve count, span, known/unknown labels and feature associations. Full archive search repeated; shared cords randomized once per replicate. Global longest match, total matching pairs and matching khipus statistics include selection across all opportunities. Robust p is largest across the three nulls. Primary endpoint is sibling matching-pair count; other endpoints are descriptive diagnostics. Short block spaces can be uninformative.',
                accounting_source='Gary Urton, El imperio inka, p296, https://repositoriodigital.bnp.gob.pe/bnp/recursos/2/html/el-imperio-inka/296/ ; six locally mapped UR63/64/66/67/68/73, missing sample #9 unavailable. Documented accounting function, not proof of exclusively nonmusical use.',
                limitations=['Only 64 pitched events, Hanacpachap measures 1-6. Other archived scores lack transcribed pitches and cannot be tested against the fixed pitch rule.',
                             'Known scores are colonial, not independently decoded Inca musical data. Manual pitch transcription remains single-pass.',
                             'Pairing, alignment and rules were chosen after inspecting data; this is exploratory, not independent validation.',
                             'Zero thickness is treated as unmeasured. Color and thickness are constant within each cord and cannot directly explain varying within-cord interval sizes.',
                             'No full-score twenty-work conclusion is supported. The corpus needs transcription before that requested comparison can be completed.'])
    files={'summary':summary,'protocol':config,'matches':matches,'constant_matches':constant,'unrelated_matches':control_matches,'nulls':nulls,
           'balanced_unrelated':dict(draws=999,seed=20261207,statistics=balanced),'KH0360_neighbors':neighbors}
    for name,value in files.items():(OUT/f'{name}.json').write_text(json.dumps(value,indent=2),encoding='utf8')
    with (OUT/'all_pair_outcomes.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(audit[0]));w.writeheader();w.writerows(audit)
    with (OUT/'KH0360_pair_outcomes.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(audit[0]));w.writeheader();w.writerows(r for r in audit if r['khipu']=='KH0360')
    hashes=[dict(path=name,sha256=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()) for name in ['data/processed/khipus.json','data/processed/sequences.json','data/processed/music.json','data/processed/unrelated_music.json','scripts/fixed_complementary.py']]
    (OUT/'input_hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf8')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--draws',type=int,default=1999)
    main(parser.parse_args().draws)
