"""Publish strict, nullable E188 search fields separately from alternative scenarios."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
import json,csv,hashlib
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'data/transcriptions/search_v1/E188';REPORT=ROOT/'reports/transcription/E188_search_v1'
INPUT='data/transcriptions/E188_complete/events.json'
def dump(path,value):path.write_text(json.dumps(value,indent=2),encoding='utf8')
def main():
    OUT.mkdir(parents=True,exist_ok=True);REPORT.mkdir(parents=True,exist_ok=True)
    score=json.loads((ROOT/INPUT).read_text());rows=[];alternatives=[];exclusions=[]
    for e in score['events']:
        n=e['normalized'];pitched=e['kind']!='rest';sp=pitched and e['strict_pitch_eligible'];st=e['strict_rhythm_eligible']
        prior=[a for a in score['events'] if a['part']==e['part'] and a['measure']==e['measure'] and a['event_in_measure']<e['event_in_measure']]
        onset_known=all(a['strict_rhythm_eligible'] for a in prior)
        row=dict(event_id=e['event_id'],work='E188',part=e['part'],measure=e['measure'],event_in_measure=e['event_in_measure'],kind=e['kind'],
            strict_written_pitch_eligible=sp,strict_duration_eligible=st,strict_onset_eligible=onset_known,
            strict_timing_eligible=st and onset_known,strict_joint_monophonic_eligible=sp and st and onset_known and e['kind']=='note',
            written_pitches=n['pitches'] if sp else None,written_pitch_indices=n['pitches_midi'] if sp else None,
            duration_quarters=e['primary_duration_quarters'] if st else None,
            measure_offset_quarters=n['measure_offset_quarters'] if onset_known else None,
            bar_grid_onset_quarters=n['onset_quarters'] if onset_known else None,
            source_folio='E188',source_system=e['source_system'],source_measure_order_in_system=e['source_measure_order_in_system'],
            source_path=e['primary_path'],source_bbox=e['primary_bbox'],source_bbox_scope=e['primary_bbox_scope'],
            edition_path=e['edition_path'],edition_system=e['edition_system'],edition_measure_order_in_system=e['edition_measure_order_in_system'],
            source_inventory_event_id=e['event_id'])
        rows.append(row)
        reasons=[]
        if pitched and not sp:reasons.append('primary_accidental_unresolved')
        if not st:reasons.append('primary_tuplet_numeral_not_verified')
        if not onset_known:reasons.append('earlier_duration_in_same_bar_unresolved')
        if reasons:
            exclusions.append(dict(event_id=e['event_id'],reasons=reasons,strict_pitch_eligible=sp,strict_timing_eligible=row['strict_timing_eligible']))
            alternatives.append(dict(event_id=e['event_id'],scenario='secondary_edition_spelling_and_metric_triplet_continuation; excluded from strict fields where unresolved',
                written_pitch_candidates=[nr['primary_pitch_candidates'] for nr in e['diplomatic']['notes']],
                edition_pitches=n['pitches'],candidate_duration_quarters=n['duration_quarters'],candidate_measure_offset_quarters=n['measure_offset_quarters'],
                written_notation=e['diplomatic']['written'],strict_use_permitted=False))
    runs=[]
    policies={'pitch_direction':'strict_written_pitch_eligible','relative_timing':'strict_timing_eligible','joint_pitch_timing':'strict_joint_monophonic_eligible'}
    for policy,flag in policies.items():
        for part in ['violin','voice','bass']:
            current=[]
            def flush():
                if current:
                    runs.append(dict(run_id=f'E188:{policy}:{part}:r{sum(r["policy"]==policy and r["part"]==part for r in runs)+1}',
                        policy=policy,part=part,event_ids=[r['event_id'] for r in current],events=len(current),measures=[current[0]['measure'],current[-1]['measure']],
                        contains_chords=any(r['kind']=='chord' for r in current)))
                    current.clear()
            for row in [r for r in rows if r['part']==part]:
                allowed=row[flag] and row['kind']!='rest' and (policy=='relative_timing' or row['kind']=='note')
                if allowed:current.append(row)
                else:flush()
            flush()
    meta=dict(schema='khipu-music-search/1.0',work='E188',inventory_input=INPUT,inventory_base_commit='c805e76',export_parent_commit='9699754',
        strict_only=True,decoding_rules_changed=False,repeat_unfolded=False,
        pitch_semantics='Written pitch spelling/register and numeric index only; no historical frequency, equal-temperament or sounding octave assertion.',
        timing_semantics='Quarter units and bar_grid_onset represent written 2/4 beat positions; no performed tempo, fermata or repeat timing. Null means unresolved, never zero.',
        run_semantics='Consecutive written events only. Ineligible events and explicit rests break all runs; chords additionally break pitch/joint monophonic runs. Blank voice bars supply no events. Never join across runs.',
        alternatives_path='alternatives.json',exclusions_path='exclusions.json',source_manifest='../../source_manifest.json',
        source_review='../../../../reports/transcription/E188_search_v1/source_review.json')
    dump(OUT/'events.json',dict(metadata=meta,events=rows));dump(OUT/'runs.json',runs);dump(OUT/'alternatives.json',alternatives);dump(OUT/'exclusions.json',exclusions)
    with (OUT/'events.csv').open('w',newline='',encoding='utf8') as f:
        flat=[{k:json.dumps(v) if isinstance(v,list) else v for k,v in r.items()} for r in rows]
        w=csv.DictWriter(f,fieldnames=list(flat[0]));w.writeheader();w.writerows(flat)
    coverage=dict(principal_events=len(rows),noteheads=sum(len(e['normalized']['pitches']) for e in score['events']),
        strict_pitch_events=sum(r['strict_written_pitch_eligible'] for r in rows),strict_pitch_noteheads=sum(len(r['written_pitches'] or []) for r in rows),
        strict_duration_events=sum(r['strict_duration_eligible'] for r in rows),strict_timing_events=sum(r['strict_timing_eligible'] for r in rows),
        strict_joint_monophonic_events=sum(r['strict_joint_monophonic_eligible'] for r in rows),
        unresolved_accidental_events=sum('primary_accidental_unresolved' in r['reasons'] for r in exclusions),
        unresolved_duration_events=sum('primary_tuplet_numeral_not_verified' in r['reasons'] for r in exclusions),
        run_coverage={policy:dict(runs=sum(r['policy']==policy for r in runs),events=sum(r['events'] for r in runs if r['policy']==policy),
            events_in_runs_at_least_four=sum(r['events'] for r in runs if r['policy']==policy and r['events']>=4),
            runs_at_least_four=sum(r['policy']==policy and r['events']>=4 for r in runs),
            longest_run=max((r['events'] for r in runs if r['policy']==policy),default=0)) for policy in policies})
    dump(REPORT/'coverage.json',coverage)
    review=dict(review_pass='E188 bounded primary-image review, 2026-12-01',
        source_system_boundary_correction=dict(previous=[[1,16],[17,25],[26,33]],reviewed=[[1,15],[16,24],[25,33]],
            evidence='Primary first system ends at modern m15; second starts with E5-D#5-C#5-D#5 (m16). Third starts E5-D5-E5-F#5 (m25). Barline count 15+9+9=33.',
            affected='Primary system/order fields for m16,m17–25,m26–33 corrected; pitches and candidate durations unchanged.'),
        triplet_review=dict(primary_explicit_violin_bars=[9,10,11,12,13,15,17,19],primary_explicit_bass_bars=[10],
            changed_from_c805e76=['E188:violin:m18:e2','E188:violin:m18:e3','E188:violin:m18:e4'],
            decision='Edition numeral evidence does not establish an independently visible primary numeral at m18. Downgraded its three eighth notes to candidate timing. Original153 unresolved duration events remain unresolved; total156.',
            resolved_prior_flagged_events=0),
        accidental_review=dict(unresolved_noteheads=17,resolved_noteheads=0,
            decision='Primary sharp/natural glyph forms remain insufficiently secure at available resolution. Secondary sharps retained only in alternatives. No guessed promotion.'),
        scope='Single-transcriber bounded image review; not independent expert adjudication. No changes to decoding or khipu data.',
        inspection_images=['reports/transcription/source_regions/E188_primary_later_system1_review.png','reports/transcription/source_regions/E188_primary_early_system2_review.png',
            'reports/transcription/source_regions/E188_primary_m13_16.png','reports/transcription/source_regions/E188_primary_final_bars.png'])
    dump(REPORT/'source_review.json',review)
    paths=[INPUT,'data/transcriptions/source_manifest.json','data/transcriptions/export_E188_search.py']+[r['path'] for r in json.loads((ROOT/'data/transcriptions/source_manifest.json').read_text()) if '0194' in r['path'] or 'Tupamaro_E188' in r['path']]+review['inspection_images']
    manifest=[]
    for p in paths:
        raw=(ROOT/p).read_bytes();row=dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
        if Path(p).suffix in ['.py','.json']:
            row['sha256_lf_normalized']=hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()
            row['text_hash_policy']='Exact snapshot byte hash plus LF-canonical hash for Git checkout line-ending portability.'
        manifest.append(row)
    dump(OUT/'input_manifest.json',manifest)
    print(json.dumps(coverage,indent=2))
if __name__=='__main__':main()
