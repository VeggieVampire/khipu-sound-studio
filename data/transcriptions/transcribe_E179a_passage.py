"""Source-bar 2 and bar-3 prefix, violin only; no editorial rebarring imposed."""
from pathlib import Path
from fractions import Fraction as F
import json,csv,hashlib
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'data/transcriptions/search_v1/E179a_passage01';REPORT=ROOT/'reports/transcription/E179a_passage01'
SOURCE='data/raw/music/RBD/II_0344_0185.jpg'
def dump(p,v):p.write_text(json.dumps(v,indent=2),encoding='utf8',newline='\n')
def main():
    OUT.mkdir(parents=True,exist_ok=True);REPORT.mkdir(parents=True,exist_ok=True)
    # Source barlines, not Vega's 4/8 editorial measures. Durations in written quarter units.
    notes=[(2,1,'E5',76,'3/2','0',[485,195,548,280],'quarter',1),
           (2,2,'E5',76,'1/2','3/2',[548,195,574,280],'eighth',0),
           (2,3,'F#5',78,'1','2',[574,185,600,280],'quarter',0),
           (2,4,'G5',79,'1','3',[600,185,628,280],'quarter',0),
           (3,1,'F#5',78,'1','0',[628,185,678,280],'quarter',0)]
    rows=[]
    for bar,slot,p,idx,dur,offset,box,typ,dots in notes:
        rows.append(dict(event_id=f'E179a:violin:sourcebar{bar:02}:e{slot}',work='E179a',part='violin',measure=bar,event_in_measure=slot,kind='note',
            strict_written_pitch_eligible=True,strict_duration_eligible=True,strict_onset_eligible=True,strict_timing_eligible=True,strict_joint_monophonic_eligible=True,
            written_pitches=[p],written_pitch_indices=[idx],duration_quarters=dur,measure_offset_quarters=offset,
            bar_grid_onset_quarters=str(F(offset)+(4 if bar==3 else 0)),
            diplomatic=dict(clef='G2',meter_glyph='compasillo/common-time form',written_type=typ,dots=dots,key_signature_sharps=['F','C'],
                            local_accidental=None,key_accidental_applied='sharp' if p.startswith('F') else None,tie_start=False,tie_stop=False),
            source_folio='E179 upper work',source_system=1,source_measure_order_in_system=bar,source_path=SOURCE,source_bbox=box,source_bbox_scope='event glyph and stem region',
            edition_path='data/raw/music/Vega_1979_complete.pdf',edition_page_one_based=10,edition_printed_page=25,
            edition_locator='4. BAILE; first two rows of edited melody; editorial bar numbers not equated with primary'))
    rows.append(dict(event_id='E179a:violin:sourcebar03:e2',work='E179a',part='violin',measure=3,event_in_measure=2,kind='rest',
        strict_written_pitch_eligible=False,strict_duration_eligible=False,strict_onset_eligible=True,strict_timing_eligible=False,strict_joint_monophonic_eligible=False,
        written_pitches=None,written_pitch_indices=None,duration_quarters=None,measure_offset_quarters='1',bar_grid_onset_quarters='5',
        diplomatic=dict(rest_glyph='7-like manuscript rest',written_type=None,dots=0,tie_start=False,tie_stop=False),
        source_folio='E179 upper work',source_system=1,source_measure_order_in_system=3,source_path=SOURCE,source_bbox=[678,190,705,245],source_bbox_scope='rest glyph region'))
    metadata=dict(schema='khipu-music-search/1.0',work='E179a',passage_id='E179a_passage01',title='Bayle del Chimo',part='violin',
        source_bars=[2,3],source_bar2_complete=True,source_bar3_prefix_only=True,full_score_complete=False,
        inventory_base_commit='2b41f44',strict_only=True,decoding_rules_changed=False,repeat_unfolded=False,
        timing_origin='Start of primary source bar2 = 0; written quarter units. No timing of preceding bar1 inferred.',
        meter_interpretation='Primary common-time/compasillo; source bar2 sums to4 written quarters. Do not substitute Vega editorial4/8/barlines.',
        pitch_semantics='Written G2 staff/register and F/C key sharps; numeric indices are comparison conveniences, not historical frequency or temperament.',
        rest_policy='Terminal rest onset known; its duration is null. Rest is not a pitched event and terminates all runs.',
        scope_limitations=['Violin only; bass not yet checked','Single-transcriber primary-image reading, not independent adjudication','No claim of a complete piece'],
        source_manifest='input_manifest.json')
    dump(OUT/'events.json',dict(metadata=metadata,events=rows))
    with (OUT/'events.csv').open('w',newline='',encoding='utf8') as f:
        flat=[dict(event_id=e['event_id'],part=e['part'],source_bar=e['measure'],kind=e['kind'],pitch=';'.join(e['written_pitches'] or []),
            onset_quarters=e['bar_grid_onset_quarters'],duration_quarters=e['duration_quarters'],strict_pitch=e['strict_written_pitch_eligible'],strict_timing=e['strict_timing_eligible'],
            tie_start=False,tie_stop=False,source_bbox=json.dumps(e['source_bbox'])) for e in rows]
        w=csv.DictWriter(f,fieldnames=list(flat[0]),lineterminator='\n');w.writeheader();w.writerows(flat)
    runs=[dict(run_id=f'E179a_passage01:{policy}:violin:r1',policy=policy,part='violin',event_ids=[e['event_id'] for e in rows[:5]],events=5,measures=[2,3],contains_chords=False) for policy in ['pitch_direction','relative_timing','joint_pitch_timing']]
    dump(OUT/'runs.json',runs)
    dump(OUT/'alternatives.json',[dict(event_id=rows[-1]['event_id'],scenario='Terminal rest may be an eighth rest; not admitted to strict timing',candidate_duration_quarters='1/2',strict_use_permitted=False)])
    dump(OUT/'exclusions.json',[dict(event_id=rows[-1]['event_id'],reasons=['terminal_rest_duration_not_adjudicated'],component='duration; pitch inapplicable')])
    paths=[SOURCE,'data/raw/music/Vega_1979_complete.pdf','data/transcriptions/transcribe_E179a_passage.py',
        'reports/transcription/source_regions/E179a_bar2_detail.png','reports/transcription/source_regions/E179a_review_1.png','reports/transcription/source_regions/E179a_Vega_opening_detail.png']
    manifest=[]
    for p in paths:
        raw=(ROOT/p).read_bytes();r=dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
        if Path(p).suffix=='.py':r['sha256_lf_normalized']=hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()
        manifest.append(r)
    dump(OUT/'input_manifest.json',manifest)
    dump(REPORT/'coverage.json',dict(source_bar2_notes=4,source_bar3_prefix_notes=1,terminal_rests=1,strict_note_events=5,
        strict_timing_note_events=5,joint_events=5,run_length=5,source_bar2_quarters='4',terminal_rest_duration_resolved=False,full_score_complete=False))
    print(json.dumps(dict(events=len(rows),strict_notes=5,pitches=[e['written_pitches'] for e in rows[:5]],onsets=[e['bar_grid_onset_quarters'] for e in rows[:5]]),indent=2))
if __name__=='__main__':main()
