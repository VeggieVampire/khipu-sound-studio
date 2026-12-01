"""Conservative E191b search export, compatible with E188 search-v1 fields."""
from pathlib import Path
import csv,json,hashlib
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'data/transcriptions/search_v1/E191b';REPORT=ROOT/'reports/transcription/E191b_search_v1'
def dump(p,v):p.write_text(json.dumps(v,indent=2),encoding='utf8')
def main():
    OUT.mkdir(parents=True,exist_ok=True);REPORT.mkdir(parents=True,exist_ok=True)
    input_path='data/transcriptions/E191b/events.json';score=json.loads((ROOT/input_path).read_text());rows=[];alternatives=[];exclusions=[]
    for e in score['events']:
        n=e['normalized'];ornament=e['part'] in ['violin','voice'] and e['measure'] in [11,16]
        sp=e['strict_pitch_eligible'] and not ornament;sd=e['strict_rhythm_eligible'] and not ornament
        previous=[p for p in score['events'] if p['part']==e['part'] and p['measure']==e['measure'] and p['event_in_measure']<e['event_in_measure']]
        so=not ornament and all(p['strict_rhythm_eligible'] for p in previous)
        row=dict(event_id=e['event_id'],work='E191b',part=e['part'],measure=e['measure'],event_in_measure=e['event_in_measure'],kind=e['kind'],
            strict_written_pitch_eligible=sp,strict_duration_eligible=sd,strict_onset_eligible=so,strict_timing_eligible=sd and so,
            strict_joint_monophonic_eligible=sp and sd and so and e['kind']=='note',
            written_pitches=n['pitches'] if sp else None,written_pitch_indices=n['pitches_midi'] if sp else None,
            duration_quarters=e['primary_duration_quarters'] if sd else None,measure_offset_quarters=n['measure_offset_quarters'] if so else None,
            bar_grid_onset_quarters=n['onset_quarters'] if so else None,source_folio='E191 lower work',source_system=e['source_system'],
            source_measure_order_in_system=e['source_measure_order_in_system'],source_path=e['primary_path'],source_bbox=e['primary_bbox'],source_bbox_scope='whole_part_system',
            edition_path=e['edition_path'],edition_system=e['edition_system'],edition_measure_order_in_system=e['edition_measure_order_in_system'],source_inventory_event_id=e['event_id'])
        rows.append(row);reasons=[]
        if ornament:reasons.append('ornament_glyph_or_placement_pending_review; principal measure withheld')
        if e['part']=='voice':reasons.append('primary_vocal_clef_pending_confirmation; pitch withheld')
        if any(len(p['primary_pitch_candidates'])>1 for p in e['diplomatic']['notes']):reasons.append('primary_accidental_unresolved')
        if not e['strict_rhythm_eligible']:reasons.append('primary_tuplet_numeral_unverified')
        if not so and not ornament:reasons.append('earlier_duration_in_same_bar_unresolved')
        if reasons:
            exclusions.append(dict(event_id=e['event_id'],reasons=reasons))
            alternatives.append(dict(event_id=e['event_id'],strict_use_permitted=False,scenario='secondary edition and principal-note rhythm; source uncertainties unresolved',
                edition_pitches=n['pitches'],primary_pitch_candidates=[p['primary_pitch_candidates'] for p in e['diplomatic']['notes']],
                candidate_duration_quarters=n['duration_quarters'],candidate_measure_offset_quarters=n['measure_offset_quarters'],written=e['diplomatic']['written']))
    runs=[];policies=dict(pitch_direction='strict_written_pitch_eligible',relative_timing='strict_timing_eligible',joint_pitch_timing='strict_joint_monophonic_eligible')
    for policy,flag in policies.items():
        for part in ['violin','voice','bass']:
            current=[]
            def flush():
                if current:
                    runs.append(dict(run_id=f'E191b:{policy}:{part}:r{sum(r["policy"]==policy and r["part"]==part for r in runs)+1}',policy=policy,part=part,
                        event_ids=[r['event_id'] for r in current],events=len(current),measures=[current[0]['measure'],current[-1]['measure']],contains_chords=False))
                    current.clear()
            for r in [r for r in rows if r['part']==part]:
                if current and current[-1]['measure']<=13<r['measure']:flush()
                if r[flag] and r['kind']=='note':current.append(r)
                else:flush()
            flush()
    metadata=dict(schema='khipu-music-search/1.0',work='E191b',inventory_input=input_path,inventory_base_commit='9699754',export_parent_commit='12700df',
        strict_only=True,decoding_rules_changed=False,repeat_unfolded=False,partial_bars=[13,14],
        timing_semantics='Written quarter units; bars13/14 each one quarter. Grace performed time, fermata lengths and repeat counts unspecified.',
        pitch_semantics='Written register/index only, no historical frequency assertion. All vocal pitch withheld pending primary clef confirmation.',
        run_semantics='Consecutive source events, broken by exclusions/rests and internal repeat13/14. Violin/voice ornament measures11/16 withheld entirely.',
        alternatives_path='alternatives.json',exclusions_path='exclusions.json')
    dump(OUT/'events.json',dict(metadata=metadata,events=rows));dump(OUT/'runs.json',runs);dump(OUT/'alternatives.json',alternatives);dump(OUT/'exclusions.json',exclusions)
    with (OUT/'events.csv').open('w',newline='',encoding='utf8') as f:
        flat=[{k:json.dumps(v) if isinstance(v,list) else v for k,v in r.items()} for r in rows]
        w=csv.DictWriter(f,fieldnames=list(flat[0]));w.writeheader();w.writerows(flat)
    coverage=dict(principal_events=233,principal_noteheads=223,graces_withheld=4,strict_pitch_events=sum(r['strict_written_pitch_eligible'] for r in rows),
        strict_timing_events=sum(r['strict_timing_eligible'] for r in rows),strict_joint_monophonic_events=sum(r['strict_joint_monophonic_eligible'] for r in rows),
        run_coverage={policy:dict(runs=sum(r['policy']==policy for r in runs),events=sum(r['events'] for r in runs if r['policy']==policy),
            runs_at_least_four=sum(r['policy']==policy and r['events']>=4 for r in runs),events_in_runs_at_least_four=sum(r['events'] for r in runs if r['policy']==policy and r['events']>=4),
            longest_run=max((r['events'] for r in runs if r['policy']==policy),default=0)) for policy in policies})
    dump(REPORT/'coverage.json',coverage)
    review=dict(primary_tuplet_review=dict(explicit_violin_bars=[1,3,18,20,22],unverified=[5],downgraded_events=[f'E191b:violin:m5:e{i}' for i in [3,4,5]],
        rationale='Primary m5 high-note group has no securely visible numeral in inspected crop; later m18/20/22 show numerals. Edition triplet retained as candidate only.'),
        unresolved_accidentals=10,unresolved_vocal_clef=True,ornament_bars_withheld=[11,16],
        independent_second_review=False,decoding_rule_changes=False,inspection_images=['reports/transcription/source_regions/E191b_primary_opening.png',
        'reports/transcription/source_regions/E191b_primary_m5_8_review.png','reports/transcription/source_regions/E191b_primary_m18_26_review.png'])
    dump(REPORT/'source_review.json',review)
    sources=json.loads((ROOT/'data/transcriptions/source_manifest.json').read_text())
    paths=[input_path,'data/transcriptions/source_manifest.json','data/transcriptions/export_E191b_search.py']+[r['path'] for r in sources if '0197' in r['path'] or 'Tuppamaro_E191b' in r['path']]+review['inspection_images']
    manifest=[]
    for p in paths:
        raw=(ROOT/p).read_bytes();r=dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
        if Path(p).suffix in ['.py','.json']:r['sha256_lf_normalized']=hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()
        manifest.append(r)
    dump(OUT/'input_manifest.json',manifest);print(json.dumps(coverage,indent=2))
if __name__=='__main__':main()
