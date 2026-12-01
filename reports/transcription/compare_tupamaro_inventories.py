"""Exact exploratory similarities using existing rules; no inference/significance."""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import json,csv,html
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'reports/transcription/tupamaro_comparisons'
MODELS=['rhythm','twist_direction','repeat_change','spacing_interval_shape']
def sign(v):return (v>0)-(v<0)
def shape(v):return tuple(x/v[0] for x in v) if v and min(v)>0 else None
def pitch(p):return 12*(int(p[-1])+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[p[0]]+int('#' in p)
def main():
    OUT.mkdir(parents=True,exist_ok=True);targets={m:defaultdict(list) for m in MODELS};totals={}
    for work,folder in [('E188','E188_complete'),('E191b','E191b')]:
        score=json.loads((ROOT/f'data/transcriptions/{folder}/events.json').read_text())
        for part in ['violin','bass']:
            all_events=[e for e in score['events'] if e['part']==part];totals[work+':'+part]=sum(e['kind']=='note' for e in all_events)
            for start in range(len(all_events)):
                for n in range(4,min(13,len(all_events)-start)+1):
                    ev=all_events[start:start+n]
                    if any(e['kind']!='note' for e in ev):continue
                    if work=='E191b' and ev[0]['measure']<=13<ev[-1]['measure']:continue
                    if work=='E191b' and any(e['measure'] in [11,16] for e in ev):continue
                    pp=[e['diplomatic']['notes'][0]['primary_pitch_candidates'] for e in ev]
                    dirs=[{sign(pitch(b)-pitch(a)) for a in aa for b in bb} for aa,bb in zip(pp,pp[1:])]
                    intervals=[{abs(pitch(b)-pitch(a)) for a in aa for b in bb} for aa,bb in zip(pp,pp[1:])]
                    onsets=[F(e['normalized']['onset_quarters']) for e in ev]
                    gaps=[b-a for a,b in zip(onsets,onsets[1:])]
                    values={}
                    if all(e['strict_rhythm_eligible'] for e in ev):values['rhythm']=gaps
                    if all(len(d)==1 for d in dirs):
                        values['twist_direction']=[next(iter(d)) for d in dirs]
                        values['repeat_change']=[int(next(iter(d))!=0) for d in dirs]
                    if all(len(i)==1 and next(iter(i))>0 for i in intervals):values['spacing_interval_shape']=[next(iter(i)) for i in intervals]
                    for model,y in values.items():
                        key=shape(y) if model in ['rhythm','spacing_interval_shape'] else tuple(y)
                        targets[model][(n,key)].append(dict(work=work,part=part,events=ev,values=y))
    sources=[s for s in json.loads((ROOT/'data/processed/sequences.json').read_text()) if s['kind']=='individual_knot']
    khipus=json.loads((ROOT/'data/processed/khipus.json').read_text());cords={(k['id'],c['id']):c for k in khipus for c in k['cords']}
    eligible={m:set() for m in MODELS};best={m:{} for m in MODELS};counts={m:dict(source_windows_tested=0,exact_source_target_window_pairs=0) for m in MODELS}
    for s in sources:
        coords=[F(str(v)) for v in s['coordinates']];lookup={k['raw']:k for k in cords[s['khipu'],s['cord']]['knots']}
        for n in range(4,len(coords)+1):
            for start in range(len(coords)-n+1):
                for reverse in [False,True]:
                    ii=list(range(start,start+n));ii=ii[::-1] if reverse else ii
                    gaps=[abs(coords[b]-coords[a]) for a,b in zip(ii,ii[1:])];twists=[lookup[s['tokens'][i]]['twist'] for i in ii]
                    values={'rhythm':gaps,'spacing_interval_shape':gaps}
                    if all(t in ['S','Z'] for t in twists):
                        td=[(a=='Z')-(b=='Z') for a,b in zip(twists,twists[1:])]
                        values.update(twist_direction=td,repeat_change=[int(v!=0) for v in td])
                    for model,x in values.items():
                        counts[model]['source_windows_tested']+=1
                        eligible[model].add((s['khipu'],s['cord']))
                        key=shape(x) if model in ['rhythm','spacing_interval_shape'] else tuple(x)
                        matches=targets[model].get((n,key),[]);counts[model]['exact_source_target_window_pairs']+=len(matches)
                        if not matches:continue
                        t=matches[0];ev=t['events'];y=t['values'];cordkey=(s['khipu'],s['cord'])
                        if cordkey in best[model] and best[model][cordkey]['events']>=n:continue
                        scale=F(y[0])/F(x[0]) if model in ['rhythm','spacing_interval_shape'] else F(1)
                        best[model][cordkey]=dict(model=model,khipu=s['khipu'],cord=s['cord'],sequence_id=s['id'],source=s['source'],source_row=s['row'],
                            source_event_ids=[s['event_ids'][i] for i in ii],source_tokens=[s['tokens'][i] for i in ii],source_twists=twists,
                            physical_coordinates_cm=list(map(str,[coords[i] for i in ii])),source_values=list(map(str,x)),target_values=list(map(str,y)),
                            mapped_source_values=[str(F(v)*scale) for v in x],global_scale=str(scale),reading='reverse' if reverse else 'forward',
                            song=t['work'],part=t['part'],measures=[ev[0]['measure'],ev[-1]['measure']],events=n,
                            fraction_of_part=f"{n}/{totals[t['work']+':'+t['part']]}",music_event_ids=[e['event_id'] for e in ev],
                            music_pitches=[e['normalized']['pitches'][0] for e in ev],music_onsets=[e['normalized']['onset_quarters'] for e in ev],
                            exact=True,mismatching_value_indices=[],simple_constant_pattern=len(set(x))==1 and len(set(y))==1,
                            uncertain_music_events=[e['event_id'] for e in ev if not e['strict_pitch_eligible']],
                            status='Exploratory, selected after searching; no adjusted p value; not decipherment.')
    failures=[]
    for model in MODELS:
        counts[model]['eligible_cords']=len(eligible[model])
        counts[model]['eligible_cords_without_exact_match']=len(eligible[model]-set(best[model]))
        failures.extend(dict(model=model,khipu=k,cord=c,result='No exact 4–13-event match under this model and retained target set') for k,c in sorted(eligible[model]-set(best[model])))
    (OUT/'unsuccessful_cords.json').write_text(json.dumps(failures,indent=2),encoding='utf8')
    selected=[]
    for model in MODELS:
        rows=sorted(best[model].values(),key=lambda r:(-r['events'],r['simple_constant_pattern'],r['khipu'],r['cord']))
        selected.extend(rows[:8]);counts[model]['cords_with_any_exact_match']=len(rows)
        counts[model]['longest_exact_events']=rows[0]['events'] if rows else 0
    for i,r in enumerate(selected,1):r['candidate_id']=f'Tupamaro-{i:02}'
    (OUT/'candidates.json').write_text(json.dumps(selected,indent=2),encoding='utf8')
    fields=['candidate_id','model','song','part','measures','events','fraction_of_part','khipu','cord','source_values','target_values','mapped_source_values','music_pitches','global_scale','reading','simple_constant_pattern','uncertain_music_events','mismatching_value_indices','status']
    with (OUT/'candidates.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(selected)
    summary=dict(source_sequences=len(sources),source_khipus=len({s['khipu'] for s in sources}),source_cords=len({(s['khipu'],s['cord']) for s in sources}),
        tested_event_lengths=[4,13],models=counts,music_part_note_totals=totals,
        exclusions='Rests and chord events break windows. E191b ornament bars11/16 excluded. Voice excluded pending clef review. Rhythm requires strict timing; pitch patterns must be invariant across accidental alternatives.',
        caveat='Exact-match counts include overlapping windows and repeated targets. They are descriptive search counts, not independent observations or false-positive estimates. No randomized/held-out controls were rerun here.')
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    esc=lambda v:html.escape(str(v))
    table=''.join('<tr>'+''.join('<td>'+esc(r[k])+'</td>' for k in fields[:-1])+'</tr>' for r in selected)
    (OUT/'comparison.html').write_text('<!doctype html><meta charset="utf-8"><title>Tupamaro exploratory comparisons</title><style>body{font:15px system-ui;margin:25px}table{border-collapse:collapse;font-size:12px}td,th{border:1px solid #aaa;padding:7px;vertical-align:top}</style><h1>Written Tupamaro patterns and measured knot runs</h1><p>Existing rules only: relative physical onset gaps; S→Z down, Z→S up, unchanged repeated; binary change; existing exploratory gap-to-absolute-interval shape. One global scale per shape, no per-event fitting. Pitch magnitude fits are numerical comparisons, not historical semitone requirements.</p><p>All results were selected after searching. No false-positive control was rerun here. Repeated or constant patterns are simple and labeled; direction matches do not imply timing or magnitude matches. Full event IDs and source coordinates are in <a href="candidates.json">JSON</a>; <a href="candidates.csv">CSV</a>; <a href="summary.json">search counts and exclusions</a>. Grace-note measures, rests and chords break target windows. Voices are not used.</p><div style="overflow:auto"><table><tr>'+''.join('<th>'+esc(k)+'</th>' for k in fields[:-1])+'</tr>'+table+'</table></div>',encoding='utf8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
