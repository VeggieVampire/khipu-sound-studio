"""Exploratory rhythm screening with selection-aware randomization and Holm correction.

One test = best window/voice/reading direction for a sequence and event count.
No sound mapping is learned from validation records. All results remain exploratory.
"""
from pathlib import Path
import argparse, collections, csv, hashlib, itertools, json, math
import numpy as np
from scipy.spatial.distance import cdist
from scipy.cluster.hierarchy import linkage, fcluster

ROOT=Path(__file__).resolve().parents[1]
SIZES=(4,8,16,32,64)

def normalize(a):
    a=np.asarray(a,dtype=float)
    if np.any(a<=0) or not np.isfinite(a).all():raise ValueError('Positive finite intervals required')
    return a/np.exp(np.log(a).mean(axis=-1,keepdims=True))

def logshape(a):return np.log(normalize(a))

def holm(ps):
    p=np.asarray(ps,float);order=np.argsort(p);out=np.empty(len(p));last=0.
    for rank,i in enumerate(order):
        last=max(last,min(1.,(len(p)-rank)*p[i]));out[i]=last
    return out

def dtw(a,b):
    a=np.asarray(a,float);b=np.asarray(b,float);d=np.full((len(a)+1,len(b)+1),np.inf);d[0,0]=0
    for i,x in enumerate(a,1):
        for j,y in enumerate(b,1):d[i,j]=abs(x-y)+min(d[i-1,j],d[i,j-1],d[i-1,j-1])
    return float(d[-1,-1]/(len(a)+len(b)))

def alignment(a,b,gap=1.):
    """Global numeric sequence alignment; mismatch is absolute difference."""
    d=np.zeros((len(a)+1,len(b)+1));d[:,0]=np.arange(len(a)+1)*gap;d[0,:]=np.arange(len(b)+1)*gap
    for i,x in enumerate(a,1):
        for j,y in enumerate(b,1):d[i,j]=min(d[i-1,j]+gap,d[i,j-1]+gap,d[i-1,j-1]+abs(x-y))
    return float(d[-1,-1])

def autocorrelation(a):
    x=np.asarray(a,float);x=x-x.mean();den=float(x@x)
    return (np.correlate(x,x,'full')[len(x)-1:]/den).tolist() if den else [1.]+[0.]*(len(x)-1)

def interval_contour(pitches):
    x=np.diff(pitches);return x.tolist(),np.sign(x).astype(int).tolist()

def target_windows(music,n):
    mats=[];refs=[]
    for p in music:
        ev=p['events'];onsets=np.array([e['onset_beats'] for e in ev]);gaps=np.diff(onsets)
        if len(ev)<n:continue
        win=np.lib.stride_tricks.sliding_window_view(gaps,n-1)
        for i,values in enumerate(win):
            mats.append(logshape(values));refs.append((p,i))
    return np.array(mats),refs

def window_matrix(gaps,n):
    gaps=np.asarray(gaps)
    w=np.lib.stride_tricks.sliding_window_view(gaps,n-1)
    # Reversal of the entire coordinate run includes every reverse window.
    return np.vstack((logshape(w),logshape(w[:,::-1])))

def best(gaps,n,targets):
    x=window_matrix(gaps,n);d=cdist(x,targets,'sqeuclidean')/(n-1)
    ix=np.unravel_index(np.argmin(d),d.shape)
    return math.sqrt(float(d[ix])),int(ix[0]),int(ix[1])

def null_min_batch(gap_sets,n,targets):
    # Batching bounds RAM even for large pendant-group sequences.
    scores=[]
    for start in range(0,len(gap_sets),16):
        batch=gap_sets[start:start+16]
        matrices=[window_matrix(gs,n) for gs in batch]
        width=len(matrices[0])
        d=cdist(np.vstack(matrices),targets,'sqeuclidean')/(n-1)
        scores.extend(np.sqrt(d.reshape(len(batch),width,-1).min(axis=(1,2))).tolist())
    return np.asarray(scores)

def test_sequence(seq,n,targets,refs,B,seed):
    coords=np.asarray(seq['coordinates'],float);g=np.diff(coords)
    score,ki,mi=best(g,n,targets)
    windows=len(coords)-n+1;reverse=ki>=windows;start=ki%windows
    idx=list(range(start,start+n))
    if reverse:idx=idx[::-1]
    p,si=refs[mi];events=p['events'][si:si+n]
    kg=np.abs(np.diff(coords[idx]));mg=np.diff([e['onset_beats'] for e in events]);lx=logshape(kg);ly=logshape(mg)
    rng=np.random.default_rng(seed)
    if len(g)<=7:
        perms=np.array(sorted(set(itertools.permutations(g.tolist()))));null=null_min_batch(perms,n,targets)
        pv=float(np.mean(null<=score+1e-12));method='exact_gap_order_permutation';draws=len(null)
    else:
        null=null_min_batch([rng.permutation(g) for _ in range(B)],n,targets)
        pv=float((1+np.count_nonzero(null<=score+1e-12))/(B+1));method='monte_carlo_gap_order';draws=B
    # Alternative null: random interior knot positions, preserving N, span and endpoints.
    # This changes the gap distribution; reported separately as sensitivity, not the primary null.
    pos_null=[]
    for _ in range(B):
        random_pos=np.r_[0,np.sort(rng.uniform(0,coords[-1]-coords[0],len(coords)-2)),coords[-1]-coords[0]]
        pos_null.append(np.diff(random_pos))
    pn=null_min_batch(pos_null,n,targets)
    posp=float((1+sum(pn<=score+1e-12))/(B+1))
    # Shuffle the full voice's onset gaps and re-run its complete window search.
    musicnull=[]
    for _ in range(B):
        shuffled=[]
        for part,_unused in {r[0]['id']:(r[0],0) for r in refs}.values():
            gaps=np.diff([e['onset_beats'] for e in part['events']]);rng.shuffle(gaps)
            if len(gaps)>=n-1:shuffled.extend(logshape(np.lib.stride_tricks.sliding_window_view(gaps,n-1)))
        musicnull.append(best(g,n,np.asarray(shuffled))[0])
    mp=float((1+sum(x<=score+1e-12 for x in musicnull))/(B+1))
    cross=np.correlate(lx-lx.mean(),ly-ly.mean(),'full')
    den=float(np.linalg.norm(lx-lx.mean())*np.linalg.norm(ly-ly.mean()))
    return dict(sequence_id=seq['id'],khipu=seq['khipu'],alias=seq['alias'],cord=seq['cord'],kind=seq['kind'],split=seq['split'],
                event_count=n,interval_count=n-1,direction='up/reverse' if reverse else 'down/forward',
                coordinate_indices=idx,physical_coordinates_cm=coords[idx].tolist(),physical_gaps_cm=kg.tolist(),
                khipu_ratios=normalize(kg).tolist(),music_ratios=normalize(mg).tolist(),
                source=seq['source'],source_row=seq['row'],source_tokens=[seq['tokens'][i] for i in idx],
                physical_event_ids=[seq['event_ids'][i] for i in idx],song=p['song'],voice=p['voice'],
                song_source=p['source'],music_start_index=si,measure_start=events[0]['measure'],measure_end=events[-1]['measure'],
                music_events=events,music_ioi_beats=mg.tolist(),rms_log_distance=score,similarity=math.exp(-score),
                p_gap_order=pv,p_random_positions=posp,p_shuffled_music=mp,null_method=method,null_draws=draws,
                searched_khipu_windows=2*windows,searched_music_windows=len(refs),seed=seed,
                dtw_diagnostic=dtw(lx,ly),alignment_diagnostic=alignment(lx,ly),
                cross_correlation_diagnostic=float(cross.max()/den) if den else None,
                transformation='v1: adjacent positive physical differences; divide by geometric mean; RMS log difference; no rounding or fitted notes',
                interpretation='exploratory_similarity_only; not evidence of musical encoding')

def main(B=199,reuse=False):
    music=json.loads((ROOT/'data/processed/music.json').read_text(encoding='utf8'))
    sequences=json.loads((ROOT/'data/processed/sequences.json').read_text(encoding='utf8'))
    cache={n:target_windows(music,n) for n in SIZES}
    rows=json.loads((ROOT/'reports/matches.json').read_text(encoding='utf8')) if reuse else []
    for s in ([] if reuse else sequences):
        for n in SIZES:
            if len(s['coordinates'])<n or len(cache[n][0])==0:continue
            seed=int.from_bytes(hashlib.sha256(f"v1:{s['id']}:{n}".encode()).digest()[:4],'big')
            rows.append(test_sequence(s,n,*cache[n],B,seed))
        if len(rows) and len(rows)%100==0:print(f'{len(rows)} tests complete',flush=True)
    # Families are defined by measurement kind; each includes both corpus splits, all lengths,
    # all source runs. Every window, song voice and direction was already searched in each null.
    for kind in sorted(set(r['kind'] for r in rows)):
        fam=[r for r in rows if r['kind']==kind]
        for key in ['gap_order','random_positions','shuffled_music']:
            qs=holm([r['p_'+key] for r in fam])
            for r,q in zip(fam,qs):r['p_holm_'+key]=float(q)
        for r in fam:r['family_tests']=len(fam);r['reject_at_005']=r['p_holm_gap_order']<=.05
    rows.sort(key=lambda r:(r['kind'],-r['event_count'],r['rms_log_distance']))
    out=ROOT/'reports';out.mkdir(exist_ok=True)
    (out/'matches.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
    if rows:
        with (out/'matches.csv').open('w',newline='',encoding='utf8') as f:
            wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader()
            wr.writerows({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in r.items()} for r in rows)
    coverage=json.loads((ROOT/'data/processed/coverage.json').read_text(encoding='utf8'))
    summary=dict(seed_scheme='SHA256(v1:sequence_id:event_count), first 32 bits',monte_carlo_draws=B,
                 workbooks=len(coverage),errors=[r for r in coverage if 'error' in r],tests=len(rows),
                 by_kind=dict(collections.Counter(r['kind'] for r in rows)),
                 by_size=dict(collections.Counter(r['event_count'] for r in rows)),
                 rejected_primary=sum(r['reject_at_005'] for r in rows),
                 min_primary_p=min([r['p_gap_order'] for r in rows] or [1]),
                 min_holm_p=min([r['p_holm_gap_order'] for r in rows] or [1]),
                 priority=[r for r in coverage if r['khipu'] in [f'KH{x:04}' for x in range(323,330)]],
                 warning='Exploratory screen. Three colonial works: complete Hanacpachap rhythm and seven-measure excerpts of two Tupamaro scores; modern editions, single-pass transcriptions. Validation records were screened with a fixed rule but are no longer pristine for future rule fitting. Finite null draws limit power. Proxy tests are not individual-knot tests.')
    (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    # Features/motifs are descriptive only; quantization is never used for the main tests.
    diagnostics=[];features=[]
    for s in sequences:
        if len(s['coordinates'])<4:continue
        x=normalize(np.diff(s['coordinates']));rounded=np.round(np.log2(x)*2).astype(int)
        motifs=collections.Counter(tuple(rounded[i:i+3]) for i in range(len(rounded)-2))
        feat=[float(np.std(np.log(x))),float(np.mean(x)),float(np.max(x)),float(len(x))]
        features.append(feat);diagnostics.append(dict(sequence_id=s['id'],kind=s['kind'],autocorrelation=autocorrelation(x),repeated_trigrams=[dict(pattern=[int(z) for z in k],count=v) for k,v in motifs.items() if v>1]))
    if len(features)>1:
        z=np.array(features);z=(z-z.mean(0))/(z.std(0)+1e-9)
        labels=fcluster(linkage(z,method='ward'),t=6,criterion='maxclust')
        for d,l in zip(diagnostics,labels):d['cluster']=int(l)
    (out/'diagnostics.json').write_text(json.dumps(diagnostics),encoding='utf8')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--permutations',type=int,default=199);p.add_argument('--reuse-matches',action='store_true');a=p.parse_args();main(a.permutations,a.reuse_matches)
