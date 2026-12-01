"""Bounded five-note query; fixed rules and all eligible individually located runs."""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import json,csv,math,html
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'reports/transcription/E179a_passage01'
def sign(v):return (v>0)-(v<0)
def shape_error(x,y):
    a=[math.log(float(v)) for v in x];b=[math.log(float(v)) for v in y];ma=sum(a)/len(a);mb=sum(b)/len(b)
    return math.sqrt(sum(((u-ma)-(v-mb))**2 for u,v in zip(a,b))/len(a))
def main():
    score=json.loads((ROOT/'data/transcriptions/search_v1/E179a_passage01/events.json').read_text())
    music=[e for e in score['events'] if e['kind']=='note'];assert len(music)==5
    times=[F(e['bar_grid_onset_quarters']) for e in music];gaps=[b-a for a,b in zip(times,times[1:])]
    pitches=[e['written_pitch_indices'][0] for e in music];contour=[sign(b-a) for a,b in zip(pitches,pitches[1:])]
    seq=[s for s in json.loads((ROOT/'data/processed/sequences.json').read_text()) if s['kind']=='individual_knot']
    khipus=json.loads((ROOT/'data/processed/khipus.json').read_text());cords={(k['id'],c['id']):c for k in khipus for c in k['cords']}
    rows=[];physical_cords=set();twist_cords=set();tested=0;missing=0
    for s in seq:
        lookup={k['raw']:k for k in cords[s['khipu'],s['cord']]['knots']};coords=[F(str(v)) for v in s['coordinates']]
        for start in range(len(coords)-4):
            for reverse in [False,True]:
                ii=list(range(start,start+5));ii=ii[::-1] if reverse else ii
                x=[abs(coords[b]-coords[a]) for a,b in zip(ii,ii[1:])]
                if min(x)<=0:continue
                tested+=1;physical_cords.add((s['khipu'],s['cord']))
                tw=[lookup[s['tokens'][i]]['twist'] for i in ii]
                td=[(a=='Z')-(b=='Z') for a,b in zip(tw,tw[1:])] if all(t in ['S','Z'] for t in tw) else None
                if td is None:missing+=1
                else:twist_cords.add((s['khipu'],s['cord']))
                scale=gaps[0]/x[0];mapped=[v*scale for v in x]
                dm=None if td is None else [i+1 for i,(a,b) in enumerate(zip(td,contour)) if a!=b]
                tm=[i+1 for i,(a,b) in enumerate(zip(mapped,gaps)) if a!=b]
                rows.append(dict(sequence_id=s['id'],khipu=s['khipu'],cord=s['cord'],source=s['source'],source_row=s['row'],
                    source_event_ids=[s['event_ids'][i] for i in ii],source_tokens=[s['tokens'][i] for i in ii],physical_coordinates_cm=[str(coords[i]) for i in ii],
                    source_twists=tw,predicted_direction=td,target_direction=contour,physical_gaps_cm=list(map(str,x)),target_onset_gaps_quarters=list(map(str,gaps)),
                    global_scale=str(scale),scale_rule='One rational global factor fixed by first gap; no per-event fitting.',mapped_gaps_quarters=list(map(str,mapped)),
                    timing_shape_error=shape_error(x,gaps),timing_mismatching_transition_indices=tm,direction_mismatching_transition_indices=dm,
                    direction_hits=None if dm is None else 4-len(dm),exact_timing=not tm,exact_direction=dm==[],exact_joint=(not tm and dm==[]),
                    reading='reverse' if reverse else 'forward',events=5,fraction_of_exported_passage='5/5 notes',
                    song='E179a Bayle del Chimo',part='violin',source_bars=[2,3],source_bar_scope='bar2 complete, bar3 first note; terminal rest excluded',
                    music_event_ids=[e['event_id'] for e in music],music_pitches=[e['written_pitches'][0] for e in music],music_onsets=list(map(str,times)),
                    uncertainty='Single-transcriber source reading. Rest duration unresolved but outside tested note run. No group-coordinate proxies.',
                    status='Exploratory five-note whole-passage query; no randomized/held-out significance result.'))
    eligible=[r for r in rows if r['predicted_direction'] is not None]
    ranked=sorted(eligible,key=lambda r:(-r['direction_hits'],r['timing_shape_error'],r['khipu'],r['cord'],r['reading']))
    selected=[];seen=set()
    for r in ranked:
        key=r['khipu'],r['cord']
        if key in seen:continue
        selected.append(r.copy());seen.add(key)
        if len(selected)==5:break
    for i,r in enumerate(selected,1):r['candidate_id']=f'E179a-P01-{i:02}'
    (OUT/'best_five.json').write_text(json.dumps(selected,indent=2),encoding='utf8')
    fields=['candidate_id','khipu','cord','events','reading','source_twists','predicted_direction','target_direction','direction_hits','physical_gaps_cm','global_scale','mapped_gaps_quarters','target_onset_gaps_quarters','timing_shape_error','direction_mismatching_transition_indices','timing_mismatching_transition_indices','exact_joint','source','source_row','status']
    with (OUT/'best_five.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(selected)
    outcomes=[]
    for key in sorted(physical_cords):
        rr=[r for r in rows if (r['khipu'],r['cord'])==key];ee=[r for r in rr if r['predicted_direction'] is not None]
        outcomes.append(dict(khipu=key[0],cord=key[1],physical_windows=len(rr),twist_eligible_windows=len(ee),
            exact_timing_windows=sum(r['exact_timing'] for r in rr),exact_direction_windows=sum(r['exact_direction'] for r in ee),exact_joint_windows=sum(r['exact_joint'] for r in ee),
            best_direction_hits=max((r['direction_hits'] for r in ee),default=None),best_timing_shape_error=min(r['timing_shape_error'] for r in rr)))
    (OUT/'all_eligible_cord_outcomes.json').write_text(json.dumps(outcomes,indent=2),encoding='utf8')
    summary=dict(query_notes=5,query_music_windows=1,shorter_queries_tested=False,source_sequences=len(seq),source_khipus=len({s['khipu'] for s in seq}),
        physical_eligible_cords=len(physical_cords),twist_eligible_cords=len(twist_cords),physical_windows_including_both_orientations=tested,
        twist_eligible_windows=len(eligible),windows_missing_twist=missing,exact_timing_windows=sum(r['exact_timing'] for r in rows),
        exact_direction_windows=sum(r['exact_direction'] for r in eligible),exact_joint_windows=sum(r['exact_joint'] for r in eligible),
        best_direction_hits=max(r['direction_hits'] for r in eligible),rank_rule='Direction mismatch fraction first; RMS centered log-gap shape error second; one best window per cord; five cords.',
        fixed_rule_constraint='Target has consecutive ascending transitions. A binary S/Z state-change sign cannot produce +1,+1 consecutively; hence an exact direction/joint match is impossible under this fixed single-cord rule.',
        inference='No null experiment or false-positive estimate; selected weak similarities are reported with failures. Accounting/group-boundary proxies were not substituted for individual knots.')
    (OUT/'comparison_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    esc=lambda x:html.escape(str(x));table=''.join('<tr>'+''.join('<td>'+esc(r[k])+'</td>' for k in fields[:-3])+'</tr>' for r in selected)
    (OUT/'comparison.html').write_text('<!doctype html><meta charset="utf-8"><title>E179a passage comparison</title><style>body{font:16px system-ui;margin:24px}table{border-collapse:collapse;font-size:12px}td,th{border:1px solid #aaa;padding:7px;vertical-align:top}</style><h1>E179a: five source-supported violin notes</h1><p>E5 E5 F#5 G5 F#5; primary source bar2 and bar3 first note. Written onset gaps:3/2,1/2,1,1. Direction:0,+1,+1,-1. Terminal rest duration is unresolved and not searched. Bass not included.</p><p>Fixed S→Z down, Z→S up, same repeated. The two successive upward steps cannot be generated by that binary single-cord rule. Thus every whole-passage direction/joint search fails; best partial agreements are displayed anyway. No decoding rule was modified.</p><p>Exactly one five-note music window, both physical orientations, individually located knots only. Ranked by direction hits then timing log-shape error, one result per cord. Global scale fixes the first gap and exposes all remaining mismatches. No fresh chance control or decipherment claim. <a href="best_five.json">Exact events and coordinates</a> · <a href="best_five.csv">CSV</a> · <a href="all_eligible_cord_outcomes.json">All cord outcomes, including failures</a> · <a href="comparison_summary.json">Scope/counts</a>.</p><div style="overflow:auto"><table><tr>'+''.join('<th>'+esc(k)+'</th>' for k in fields[:-3])+'</tr>'+table+'</table></div>',encoding='utf8')
    print(json.dumps(summary,indent=2));print(json.dumps([{k:r[k] for k in ['candidate_id','khipu','cord','source_twists','predicted_direction','direction_hits','physical_gaps_cm','timing_shape_error']} for r in selected],indent=2))
if __name__=='__main__':main()
