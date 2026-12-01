"""Complete E188 written-order event inventory with explicit reading uncertainty.

Keeps checkpoint data unchanged. Quarter values in normalized fields may use
flagged tuplet continuation; diplomatic notation and uncertainty remain separate.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import csv,json,hashlib
from transcribe_tupamaro import VIOLIN,BASS,midi,PRIMARY,EDITION,source_box as early_primary_box,edition_box as early_edition_box

ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'data/transcriptions/E188_complete';REPORT=ROOT/'reports/transcription/E188_complete'
T=['1','1/3','1/3','1/3'];CH='D4+B4+G5'
V={bar:(p,d) for bar,(p,d) in VIOLIN.items()}
V.update({
 9:(['r','D5','E5','F#5'],T),10:([CH,'F#5','G5','A5'],T),11:([CH,'F#5','E5','F#5'],T),
 12:([CH,'F#5','G5','A5'],T),13:([CH,'D#5','E5','F#5'],T),14:(['E5','D#5','C#5','D#5'],T),
 15:(['E5','D#5','E5','F#5'],T),16:(['E5','D#5','C#5','D#5'],T),17:(['E5','D5','E5','F#5'],T),
 18:([CH,'F#5','E5','F#5'],T),19:([CH,'F#5','G5','A5'],T),20:(['G5','A5','G5','F#5'],T),
 21:(['G5','A5','G5','F#5'],T),22:(['E5','F#5','E5','D#5'],T),23:(['E5','F#5','E5','D5'],T),
 24:(['E5','F#5','E5','D#5'],T),25:(['E5','D5','E5','F#5'],T),26:([CH,'A5','G5','F#5'],T),
 27:([CH,'D5','E5','F#5'],T),28:([CH,'A5','G5','F#5'],T),29:([CH,'A5','G5','F#5'],T),
 30:(['E5','F#5','E5','D#5'],T),31:(['E5','A4','G4','F#4'],T),32:(['E4','A5','G5','F#5'],T),33:(['E5','r'],['1','1'])})
B={bar:(p,['1','1']) for bar,p in BASS.items()};B[9]=(['r'],['2'])
for bar in range(10,33):
    root='G3' if bar in [10,11,12,13,18,19,20,21,26,27,28] else 'E3'
    lower='D3' if bar in [10,11,12,18,19,20,26,27,28] else 'B2'
    B[bar]=([root,'r'],['1','1']) if bar in [17,25] else ([root,lower,lower,lower],T)
B[33]=(['E3','r'],['1','1'])
VOICE={
 17:(['r','D5','E5','F#5'],T),18:(['G5','F#5','E5','F#5'],T),19:(['G5','D5','E5','F#5'],T),
 20:(['G5','A5','G5','F#5'],T),21:(['G5','A5','G5','F#5'],T),22:(['E5','F#5','E5','D#5'],T),
 23:(['E5','F#5','E5','D5'],T),24:(['E5','F#5','E5','D#5'],T),25:(['E5','D5','E5','F#5'],T),
 26:(['G5','A5','G5','F#5'],T),27:(['G5','D5','E5','F#5'],T),28:(['G5','A5','G5','F#5'],T),
 29:(['G5','A5','G5','F#5'],T),30:(['E5','F#5','E5','D#5'],T),31:(['E5','A4','G4','F#4'],T),
 32:(['E4','A5','G5','F#5'],T),33:(['E5','r'],['1','1'])}
MODERN_SYSTEMS=[(1,7),(8,14),(15,21),(22,27),(28,33)]
MODERN_Y={'violin':[(18,64),(149,191),(275,313),(407,446),(530,571)],'voice':[(68,99),(194,226),(314,361),(445,483),(575,612)],'bass':[(103,136),(232,262),(365,399),(490,523),(611,649)]}
PRIMARY_Y={'violin':[(255,350),(550,640),(860,945)],'voice':[(375,450),(650,755),(955,1065)],'bass':[(455,545),(775,855),(1070,1155)]}

def location(part,bar):
    si=0 if bar<=15 else (1 if bar<=24 else 2);source_start=[1,16,25][si]
    mi=next(i for i,(a,b) in enumerate(MODERN_SYSTEMS) if a<=bar<=b)
    py=PRIMARY_Y[part][si];my=MODERN_Y[part][mi]
    return dict(primary_path=PRIMARY,primary_bbox=early_primary_box(part,bar) if bar<=8 else [225,py[0],2140,py[1]],
                primary_bbox_scope='measure' if bar<=8 else 'whole_part_system',source_folio='E188',source_system=si+1,source_measure_order_in_system=bar-source_start+1,
                edition_path=EDITION,edition_bbox=early_edition_box(part,bar) if bar<=8 else [40,my[0],544,my[1]],edition_bbox_scope='measure' if bar<=8 else 'whole_part_system',
                edition_system=mi+1,edition_measure_order_in_system=bar-MODERN_SYSTEMS[mi][0]+1)

def main():
    OUT.mkdir(parents=True,exist_ok=True);REPORT.mkdir(parents=True,exist_ok=True)
    events=[];coverage=[];uncertainties=[];diplomatic=[];notes=[]
    for part,music in [('violin',V),('voice',VOICE),('bass',B)]:
        for bar in range(1,34):
            loc=location(part,bar);blank=part=='voice' and bar<17
            coverage.append(dict(part=part,measure=bar,meter='2/4',key_signature={'F':1},source_state='blank_staff' if blank else 'notated',normalized_bar_quarters='2',**loc))
            if blank:
                diplomatic.append(dict(part=part,measure=bar,source_notation='blank staff; no explicit rest glyph',**loc));continue
            pitches,durations=music[bar];offset=F(0);accidental_state={}
            for slot,(token,dur) in enumerate(zip(pitches,durations),1):
                rest=token=='r';chord='+' in token;pp=[] if rest else token.split('+');uid=f'E188:{part}:m{bar}:e{slot}'
                triple=dur=='1/3';explicit_tuplet=triple and ((part=='violin' and bar in [9,10,11,12,13,15,17,18,19]) or (part=='bass' and bar==10))
                primary_explicit_tuplet=triple and ((part=='violin' and bar in [9,10,11,12,13,15,17,19]) or (part=='bass' and bar==10))
                implicit_tuplet=triple and not primary_explicit_tuplet
                written=dict(type='eighth' if triple or dur=='3/4' else ('16th' if dur=='1/4' else ('measure_rest' if rest and dur=='2' else 'quarter')),
                             dots=1 if dur=='3/4' else 0,tuplet={'actual':3,'normal':2,'numeral_explicit_in_edition':explicit_tuplet,'numeral_explicit_in_primary_review':primary_explicit_tuplet,'continuation_interpretation':implicit_tuplet} if triple else None)
                reading=[];strict_pitch=True
                for p in pp:
                    chromatic=('#' in p and not p.startswith('F'));letter=p[0]+p[-1]
                    explicit_accidental=chromatic and accidental_state.get(letter)!=1
                    if chromatic:accidental_state[letter]=1
                    candidates=[p.replace('#',''),p] if chromatic else [p]
                    strict_pitch &= not chromatic
                    nr=dict(pitch_diatonic=p.replace('#',''),accidental_explicit_edition='sharp' if explicit_accidental else None,
                            accidental_carried_within_measure=chromatic and not explicit_accidental,key_signature_accidental='sharp' if p.startswith('F') else None,
                            accidental_primary_status='glyph requires independent confirmation' if chromatic else 'no unresolved local accidental',
                            primary_pitch_candidates=candidates,normalized_pitch=p,normalized_midi=midi(p),strict_pitch_eligible=not chromatic)
                    reading.append(nr);notes.append(dict(event_id=uid,note_in_event=len(reading),part=part,measure=bar,normalized_pitch=p,normalized_midi=midi(p),strict_pitch_eligible=not chromatic))
                    if chromatic:uncertainties.append(dict(id=f'U-E188-{part}-m{bar}-{letter}',event_id=uid,kind='primary_accidental',edition_pitch=p,primary_candidates=candidates,
                                                           comment='Explicit/carried secondary-edition sharp retained only as a flagged normalized candidate; not guessed into a strict primary pitch.',**loc))
                event=dict(event_id=uid,part=part,measure=bar,event_in_measure=slot,kind='rest' if rest else ('chord' if chord else 'note'),
                           diplomatic=dict(written=written,notes=reading,primary_clef='C1' if part=='voice' else ('G2' if part=='violin' else 'F4'),
                                           edition_clef='F4' if part=='bass' else 'G2',explicit_rest=rest),
                           normalized=dict(onset_quarters=str(F((bar-1)*2)+offset),measure_offset_quarters=str(offset),duration_quarters=dur,
                                           pitches=pp,pitches_midi=[midi(p) for p in pp],assumption='metric 2/4 grid; implicit triplet continuation' if implicit_tuplet else 'written meter and indicated values'),
                           strict_pitch_eligible=strict_pitch and not rest,strict_rhythm_eligible=not implicit_tuplet,
                           primary_duration_quarters=None if implicit_tuplet else dur,
                           tie_start=False,tie_stop=False,**loc)
                events.append(event);offset+=F(dur)
                if implicit_tuplet:uncertainties.append(dict(id=f'U-E188-{part}-m{bar}-tuplet',event_id=uid,kind='implicit_tuplet_continuation',
                                                           written_value='eighth note without securely verified primary tuplet numeral',normalized_candidate_quarters='1/3',
                                                           alternative_unmodified_eighth_quarters='1/2',action='Strict timing excluded; original note value retained separately.',**loc))
                diplomatic.append(dict(event_id=uid,part=part,measure=bar,token=token,written=written,source_layer='primary-aligned, modern edition spelling retained with flags',**loc))
            assert offset==2,(part,bar,offset)
    uncertainties.append(dict(id='U-E188-repeat-target',kind='repeat',measure=33,source_notation='end-repeat barline, no explicit opening repeat',normalized_repeat_target=None,
                              action='Do not unfold or choose a repeat target silently.'))
    uncertainties.append(dict(id='U-E188-register',kind='performance_register',measure=32,parts=['voice','violin'],written_movement=['E4','A5'],
                              comment='Large written leap retained as read; no octave correction or historical sounding register inferred. Independent review requested.'))
    metadata=dict(work_id='E188',title='Tonada el tupamaro. Caxamarca.',meter='2/4',key_signature={'F':1},written_measures=33,
                  full_piece_event_coverage_complete=True,all_readings_certain=False,independent_second_transcriber_review=False,
                  source_system_measure_ranges=[[1,15],[16,24],[25,33]],edition_system_measure_ranges=MODERN_SYSTEMS,
                  tempo_marks=[dict(measure=1,original='Aleg.°',normalized_text='Allegro'),dict(measure=9,original='Grave',normalized_text='Grave')],
                  dynamics=[dict(measure=13,original='p.°',interpretation='piano probable; no numeric velocity assigned')],
                  repeats=[dict(measure=33,kind='end_repeat',start_measure=None,times=None,unfolded=False)],
                  source_clefs={'violin':'G2','voice':'C1 soprano clef, normalized edition G2','bass':'F4'},
                  normalization='Quarter-note rational grid is a representation convention. Flagged continued triplets have candidate timing, with primary duration left null. No historical frequency, tempo or sounding octave is inferred.',
                  correction_to_checkpoint='Initial checkpoint estimated34 measures; complete barline count is33 (7+7+7+6+6 in the edition). Checkpoint event data were not overwritten.')
    (OUT/'events.json').write_text(json.dumps(dict(metadata=metadata,events=events,measure_coverage=coverage),indent=2),encoding='utf8')
    (OUT/'diplomatic_notation.json').write_text(json.dumps(diplomatic,indent=2),encoding='utf8')
    with (OUT/'notes.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(notes[0]));w.writeheader();w.writerows(notes)
    flat=[]
    for e in events:
        flat.append(dict(event_id=e['event_id'],part=e['part'],measure=e['measure'],kind=e['kind'],onset_quarters=e['normalized']['onset_quarters'],
                         measure_offset_quarters=e['normalized']['measure_offset_quarters'],duration_candidate_quarters=e['normalized']['duration_quarters'],
                         primary_duration_quarters=e['primary_duration_quarters'],pitches=';'.join(e['normalized']['pitches']),
                         strict_pitch_eligible=e['strict_pitch_eligible'],strict_rhythm_eligible=e['strict_rhythm_eligible'],primary_path=e['primary_path'],source_folio='E188',
                         source_system=e['source_system'],source_measure_order_in_system=e['source_measure_order_in_system'],edition_system=e['edition_system'],edition_measure_order_in_system=e['edition_measure_order_in_system']))
    with (OUT/'events.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(flat[0]));w.writeheader();w.writerows(flat)
    (REPORT/'uncertainties.json').write_text(json.dumps(uncertainties,indent=2),encoding='utf8')
    summary=dict(work_id='E188',measures=33,part_measure_records=len(coverage),events=len(events),noteheads=len(notes),rests=sum(e['kind']=='rest' for e in events),
                 blank_voice_measures=16,chord_events=sum(e['kind']=='chord' for e in events),strict_pitch_noteheads=sum(n['strict_pitch_eligible'] for n in notes),
                 flagged_rhythm_events=sum(not e['strict_rhythm_eligible'] for e in events),full_event_coverage=True,all_readings_certain=False)
    (REPORT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
