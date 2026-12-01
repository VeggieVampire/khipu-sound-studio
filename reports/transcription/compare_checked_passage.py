"""Inspect existing decoding hypotheses against newly checked music; no new rules.

All khipu positions come from individual-knot runs. No fresh significance claim.
"""
from pathlib import Path
from fractions import Fraction as F
import json,csv,itertools,html
import numpy as np

ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'reports/transcription'
def direction(x):return tuple((b>a)-(b<a) for a,b in zip(x,x[1:]))
def ranks(x):
    mapping={v:i for i,v in enumerate(sorted(set(x)))};return tuple(mapping[v] for v in x)
def pitch(name):
    return 12*(int(name[-1])+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[name[0]]+(1 if '#' in name else 0)
def norm(x):
    a=np.array(x,float);return np.log(a)-np.log(a).mean()

def main():
    score=json.loads((ROOT/'data/transcriptions/E188/events.json').read_text());parts={p:[e for e in score['events'] if e['part']==p] for p in ['violin','bass']}
    seq=[s for s in json.loads((ROOT/'data/processed/sequences.json').read_text()) if s['kind']=='individual_knot']
    khipus=json.loads((ROOT/'data/processed/khipus.json').read_text());cords={(k['id'],c['id']):c for k in khipus for c in k['cords']}
    candidates=[]
    target={}
    for n in range(4,14):
        rows=[]
        for part,events in parts.items():
            for start in range(len(events)-n+1):
                ev=events[start:start+n];times=list(map(lambda e:F(e['onset_quarters']),ev));gaps=[b-a for a,b in zip(times,times[1:])]
                alternatives=[tuple(pitch(x) for x in choice) for choice in itertools.product(*(e['primary_pitch_candidates'] for e in ev))]
                dirs={direction(v) for v in alternatives};rr={ranks(v) for v in alternatives};intervals={tuple(abs(b-a) for a,b in zip(v,v[1:])) for v in alternatives}
                rows.append(dict(part=part,events=ev,onsets=times,gaps=gaps,direction=next(iter(dirs)) if len(dirs)==1 else None,
                                 ranks=next(iter(rr)) if len(rr)==1 else None,intervals=next(iter(intervals)) if len(intervals)==1 else None,checked_part_events=len(events)))
        target[n]=rows
    for s in seq:
        lookup={k['raw']:k for k in cords[s['khipu'],s['cord']]['knots']};coords=list(map(lambda x:F(str(x)),s['coordinates']))
        for n in range(4,min(13,len(coords))+1):
            best={}
            for start in range(len(coords)-n+1):
                indices=list(range(start,start+n))
                for reverse in [False,True]:
                    ii=indices[::-1] if reverse else indices
                    gaps=[abs(coords[b]-coords[a]) for a,b in zip(ii,ii[1:])]
                    twists=[lookup[s['tokens'][i]]['twist'] for i in ii]
                    td=tuple((a=='Z')-(b=='Z') for a,b in zip(twists,twists[1:])) if all(t in ['S','Z'] for t in twists) else None
                    for t in target[n]:
                        tests=[('rhythm',gaps,t['gaps'],float(np.sqrt(np.mean((norm(gaps)-norm(t['gaps']))**2))),None)]
                        if td is not None and t['direction'] is not None:
                            y=t['direction'];hits=sum(a==b for a,b in zip(td,y));tests.append(('twist_direction',td,y,1-hits/(n-1),hits))
                            mask=tuple(int(v!=0) for v in td);ymask=tuple(int(v!=0) for v in y);hits=sum(a==b for a,b in zip(mask,ymask));tests.append(('repeat_change',mask,ymask,1-hits/(n-1),hits))
                        if t['intervals'] is not None and min(t['intervals'])>0:
                            y=t['intervals'];tests.append(('spacing_interval_shape',gaps,y,float(np.sqrt(np.mean((norm(gaps)-norm(y))**2))),None))
                        for model,x,y,error,hits in tests:
                            if model in best and error>=best[model]['error']-1e-12:continue
                            music=t['events']
                            scale=str(F(str(y[0]))/F(str(x[0]))) if model in ['rhythm','spacing_interval_shape'] else None
                            mapped=[str(F(str(v))*F(scale)) for v in x] if scale else list(x)
                            mismatches=[i+1 for i,(a,b) in enumerate(zip(mapped,y)) if (F(str(a))!=F(str(b)) if scale else a!=b)]
                            exact=not mismatches
                            best[model]=dict(model=model,khipu=s['khipu'],cord=s['cord'],sequence_id=s['id'],source=s['source'],source_row=s['row'],
                                             source_event_ids=[s['event_ids'][i] for i in ii],source_tokens=[s['tokens'][i] for i in ii],physical_coordinates_cm=[str(coords[i]) for i in ii],
                                             source_values=list(map(str,x)),mapped_source_values=mapped,target_values=list(map(str,y)),global_scale=scale,
                                             reading='reverse' if reverse else 'forward',events=n,error=error,exact=exact,matched_transition_count=hits,
                                             mismatching_value_indices=mismatches,song='El Tupamaro',folio='E188',part=t['part'],
                                             measures=[music[0]['measure'],music[-1]['measure']],music_event_ids=[e['event_id'] for e in music],
                                             matched_fraction_of_checked_part=f"{n}/{t['checked_part_events']}",
                                             comparison_elements=n-1,simple_constant_pattern=len(set(x))==1 and len(set(y))==1,
                                             music_uncertainties=[e['event_id'] for e in music if not e['strict_pitch_eligible']],
                                             uncertainty_policy='Contour/equality only when identical under every retained accidental alternative; interval comparison only when invariant. Rhythm does not require pitches.',
                                             measurement_tier='individually located knots; no group-boundary proxies',statistical_status='exploratory unadjusted similarity, not decipherment')
            candidates.extend(best.values())
    selected=[]
    for model in ['rhythm','twist_direction','repeat_change','spacing_interval_shape']:
        rows=sorted([r for r in candidates if r['model']==model],key=lambda r:(r['error'],-r['events'],r['khipu']))
        seen=set()
        for r in rows:
            key=r['khipu'],r['cord']
            if key in seen:continue
            selected.append(r);seen.add(key)
            if len(seen)>=8:break
    for i,row in enumerate(selected,1):row['candidate_id']=f'E188-checkpoint-{i:02}'
    (OUT/'candidate_comparisons.json').write_text(json.dumps(selected,indent=2),encoding='utf8')
    fields=['candidate_id','model','khipu','cord','events','part','measures','source_values','mapped_source_values','target_values','error','exact','matched_fraction_of_checked_part','simple_constant_pattern','mismatching_value_indices','music_uncertainties','source','source_row','reading','global_scale','statistical_status']
    with (OUT/'candidate_comparisons.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(selected)
    def esc(x):return html.escape(str(x))
    table=''.join('<tr>'+''.join(f'<td>{esc(r[k])}</td>' for k in ['candidate_id','model','khipu','cord','events','part','measures','source_values','mapped_source_values','target_values','error','simple_constant_pattern'])+'</tr>' for r in selected)
    text=f'''<!doctype html><html><head><meta charset="utf-8"><title>E188 checked passage and exploratory candidates</title><style>body{{font:16px/1.5 system-ui;margin:25px;color:#183334}}table{{border-collapse:collapse;font-size:12px}}td,th{{border:1px solid #aaa;padding:7px;vertical-align:top}}.scroll{{overflow:auto}}img{{max-width:100%}}</style></head><body><h1>E188 source-checked checkpoint: measures 1–8</h1><p>52 instrumental note events; 24 voice/measure coverage records; 49 strict pitch readings and three D-accidental readings retained with primary-source alternatives. Blank vocal staves are not converted to explicit rests. This is not yet a complete piece.</p><p>Rules reused: exact/approximate normalized physical onset spacing; fixed S→Z down/Z→S up/same repeat; binary change/repeat; existing spacing-to-interval-size hypothesis. No per-note fitting, new decoding rule, or missing pitch invention. Rhythm and interval distances are RMS log-shape errors; lower is closer. Contour error is the fraction of differing transitions. A constant interval/equal-spacing fit is simple and labeled.</p><p>Each candidate reports selected source events, song/part/measures, event count and fraction of the 36-note violin or 16-note bass checked passage, side-by-side values, global transformation, mismatches and accidental uncertainty in the linked JSON/CSV. No fresh significance test has been run for these new targets. Shape resemblance is not evidence of decipherment.</p><p><a href="candidate_comparisons.csv">Ranked candidate table CSV</a> · <a href="candidate_comparisons.json">Complete comparison records</a> · <a href="../../data/transcriptions/E188/events.json">Event table</a> · <a href="E188/uncertainties.json">Uncertainties</a></p><div class="scroll"><table><tr>'''+''.join(f'<th>{esc(k)}</th>' for k in ['ID','Model','Khipu','Cord','Events','Part','Measures','Source values','Mapped source','Music values','Error','Simple constant'])+f'''</tr>{table}</table></div><h2>Original and secondary notation remain distinct</h2><p><a href="../../data/raw/music/RBD/II_0344_0194.jpg">Original Real Biblioteca E188 plate</a> · <a href="../../data/raw/music/Tupamaro_E188_reproduction.jpg">Palmiero 2011 edited reproduction</a>. Event and measure records contain exact source image bounding boxes.</p></body></html>'''
    (OUT/'candidate_comparisons.html').write_text(text,encoding='utf8')
    print(json.dumps(dict(candidates=len(selected),best_by_model=[{k:r[k] for k in ['model','khipu','cord','events','part','measures','source_values','target_values','exact','error']} for r in selected if r['candidate_id'] in ['E188-checkpoint-01','E188-checkpoint-09','E188-checkpoint-17','E188-checkpoint-25']]),indent=2))

if __name__=='__main__':main()
