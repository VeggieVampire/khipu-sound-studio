"""E191b written-order inventory. Grace-note time and repeat unfolding unresolved."""
from pathlib import Path
from fractions import Fraction as F
import csv,json
from transcribe_tupamaro import midi
ROOT=Path(__file__).resolve().parents[2]
PRIMARY='data/raw/music/RBD/II_0344_0197.jpg'
EDITION='data/raw/music/Tuppamaro_E191b_reproduction.jpg'
A=['3/4','1/4','1/3','1/3','1/3'];D=['3/4','1/4','1/2','1/2']
V={
1:('E5 E5 E5 B4 A5',A),2:('G5 E5 E5 D#5',D),3:('E5 E5 E5 F#5 G5',A),4:('G5 E5 E5 D#5',D),
5:('E5 B5 B5 F#5 A5',A),6:('G5 E5 E5 D#5',D),7:('E5 G5 E5 F#5 A5 F#5',['1/2','1/4','1/4','1/4','1/2','1/4']),
8:('G5 E5 E5 D#5',D),9:('E5 r B4 B4',['1','1/2','1/4','1/4']),
10:('E5 B4 E5 E5 D5',['1/2','1/2','1/4','1/2','1/4']),11:('B4 r E5 D5',['1','1/2','1/4','1/4']),
12:('B4 B4 G4 A4',['3/4','1/4','3/4','1/4']),13:('D5 D5',['1/2','1/2']),14:('E5 D5',['1/2','1/2']),
15:('B4 B4 B4 G4 A4',['1/2','1/2','1/2','1/4','1/4']),16:('B4 A4 A4',['1','1/2','1/2']),
17:('G4 E4 E4 D#4 E4',['1/2','1/2','1/2','1/4','1/4']),18:('E4 E5 E5 B4 A5',A),
19:('G5 E5 E5 D#5',D),20:('E5 E5 E5 F#5 A5',A),21:('G5 E5 E5 D#5',['3/4','1/4','3/4','1/4']),
22:('E5 B5 B5 F#5 A5',A),23:('G5 E5 E5 D#5',D),24:('E5 G5 E5 F#5 A5 F#5',['1/2','1/4','1/4','1/4','1/2','1/4']),
25:('G5 E5 E5 D#5',D),26:('E5 r',['1','1'])}
B={i:('E3 E2 E3 B2',['1/2']*4) for i in range(1,27)}
B.update({9:('E3 r',['1','1']),10:('E3 E2 E3 E2',['1/2']*4),11:('G3 r',['1','1']),
12:('G3 G3',['1','1']),13:('D3',['1']),14:('r',['1']),15:('G3 G3',['1','1']),
16:('G3 B2 B2',['1','1/2','1/2']),17:('E3 B2 B2',['1','1/2','1/2']),
18:('E3 E2 E3 E2',['1/2']*4),26:('E3 E2 E3',['1/2','1/2','1'])})
VOICE={i:V[i] for i in range(10,18)}
VOICE.update({9:('r r B4 B4',['1','1/2','1/4','1/4']),18:('E4 r',['1','1'])})
LYRICS={9:['De','los'],10:['ba-','ños','don','dees','tu-'],11:['be','lue','go'],12:['mi-','nea','tu','lla-'],13:['ma','da'],
14:['Sin','tien-'],15:['do','yo','tu','be','ni-'],16:['da','con-','fu-'],17:['so','de','tu','lle-','ga-'],18:['da.']}
SYSTEMS=[(1,7),(8,15),(16,21),(22,26)]
EY={'violin':[(16,62),(164,204),(307,346),(446,483)],'voice':[(70,101),(212,252),(356,395),(494,532)],'bass':[(115,144),(259,281),(402,430),(541,567)]}
PY={'violin':[(826,925),(1130,1245)],'voice':[(938,1012),(1230,1307)],'bass':[(1035,1115),(1325,1415)]}
def loc(part,bar):
    si=0 if bar<=11 else 1;start=1 if si==0 else 12
    mi=next(i for i,(a,b) in enumerate(SYSTEMS) if a<=bar<=b);py=PY[part][si];ey=EY[part][mi]
    return dict(primary_path=PRIMARY,primary_bbox=[235,py[0],2185,py[1]],primary_bbox_scope='whole_part_system',
                source_folio='E191 lower work',source_system=si+1,source_measure_order_in_system=bar-start+1,
                edition_path=EDITION,edition_bbox=[30,ey[0],475,ey[1]],edition_bbox_scope='whole_part_system',
                edition_system=mi+1,edition_measure_order_in_system=bar-SYSTEMS[mi][0]+1)
def main():
    out=ROOT/'data/transcriptions/E191b';report=ROOT/'reports/transcription/E191b'
    out.mkdir(parents=True,exist_ok=True);report.mkdir(parents=True,exist_ok=True)
    events=[];coverage=[];uncertain=[];graces=[];notes=[]
    start={};clock=F(0)
    for bar in range(1,27):start[bar]=clock;clock+=1 if bar in [13,14] else 2
    for part,music in [('violin',V),('voice',VOICE),('bass',B)]:
        for bar in range(1,27):
            location=loc(part,bar);blank=bar not in music;length=1 if bar in [13,14] else 2
            coverage.append(dict(part=part,measure=bar,meter='2/4',key_signature={'F':1},source_state='blank_staff' if blank else 'notated',
                                 written_bar_quarters=str(length),partial_bar=length==1,**location))
            if blank:continue
            pp,dd=music[bar];offset=F(0);ly=iter(LYRICS.get(bar,[]));state={}
            for slot,(p,d) in enumerate(zip(pp.split(),dd),1):
                uid=f'E191b:{part}:m{bar}:e{slot}';rest=p=='r';chromatic='#' in p and not p.startswith('F')
                explicit=chromatic and p not in state;state[p]=True
                nr=[] if rest else [dict(normalized_pitch=p,normalized_midi=midi(p),primary_pitch_candidates=[p.replace('#',''),p] if chromatic else [p],
                        accidental_explicit_edition='sharp' if explicit else None,accidental_carried=chromatic and not explicit,
                        key_signature_accidental='sharp' if p.startswith('F') else None,strict_pitch_eligible=not chromatic and part!='voice')]
                triple=d=='1/3'
                written=dict(type='eighth' if triple or d in ['1/2','3/4'] else ('16th' if d=='1/4' else 'quarter'),dots=int(d=='3/4'),
                             tuplet={'actual':3,'normal':2,'numeral_explicit_in_edition':True,'numeral_explicit_in_primary_review':bar in [1,3,18,20,22]} if triple else None)
                lyric=next(ly,None) if part=='voice' and not rest else None
                e=dict(event_id=uid,part=part,measure=bar,event_in_measure=slot,kind='rest' if rest else 'note',
                       diplomatic=dict(written=written,notes=nr,explicit_rest=rest,primary_clef='C1 probable; confirm independently' if part=='voice' else ('G2' if part=='violin' else 'F4'),
                                       edition_clef='F4' if part=='bass' else 'G2',edition_lyric=lyric,primary_lyric_transcribed=False),
                       normalized=dict(onset_quarters=str(start[bar]+offset),measure_offset_quarters=str(offset),duration_quarters=d,pitches=[] if rest else [p],pitches_midi=[] if rest else [midi(p)]),
                       primary_duration_quarters=None if triple and bar==5 else d,strict_pitch_eligible=not chromatic and not rest and part!='voice',strict_rhythm_eligible=not(triple and bar==5),
                       fermata_edition=(bar==11 and slot==1 and part=='voice') or (bar==16 and slot==1),tie_start=False,tie_stop=False,**location)
                events.append(e);offset+=F(d)
                if triple and bar==5:uncertain.append(dict(event_id=uid,kind='primary_tuplet_numeral_unverified',edition_duration_quarters=d,action='Primary m5 numeral not visible; candidate triplet duration excluded from strict timing.',**location))
                if not rest:notes.append(dict(event_id=uid,part=part,measure=bar,pitch=p,midi=midi(p),strict_pitch_eligible=not chromatic and part!='voice'))
                if chromatic:uncertain.append(dict(event_id=uid,kind='primary_accidental',primary_candidates=nr[0]['primary_pitch_candidates'],
                    action='Secondary sharp retained as candidate; excludes strict pitch until primary glyph independently resolved.',**location))
            assert offset==length,(part,bar,offset,length)
            if part in ['violin','voice'] and bar in [11,16]:
                graces.append(dict(grace_id=f'E191b:{part}:m{bar}:g1',part=part,measure=bar,before_event=f'E191b:{part}:m{bar}:e1',
                                   edition_pitch='C5',edition_written_type='eighth grace',normalized_duration_quarters=None,
                                   performance_onset=None,primary_reading_status='ornament requires independent glyph confirmation',strict_comparison_eligible=False,**location))
    metadata=dict(work_id='E191b',title='Tonada el tuppamaro de Caxamarca',written_measures=26,meter='2/4',key_signature={'F':1},
        full_piece_event_coverage_complete=True,all_readings_certain=False,independent_second_transcriber_review=False,
        source_system_measure_ranges=[[1,11],[12,26]],edition_system_measure_ranges=SYSTEMS,
        partial_bars=[dict(measure=13,quarters='1',role='end of first repeated section'),dict(measure=14,quarters='1',role='pickup of second section')],
        tempo_marks=[dict(measure=1,original='Adag.°',normalized_text='Adagio')],
        repeats=[dict(measure=13,kind='end_repeat',start_measure=None,times=None,unfolded=False),dict(measure=14,kind='start_repeat'),dict(measure=26,kind='end_repeat',start_measure=14,times=None,unfolded=False)],
        normalization='Written order only. Rational note values describe edition notation, not historical tempo/frequency. Grace performance timing and fermata lengths remain unspecified.',
        blank_voice_interpretation='Bracketed edition rest symbols correspond to blank primary staves; retained as blank coverage, not explicit rests.',
        source_manifest='data/transcriptions/source_manifest.json')
    uncertain.extend([dict(kind='repeat_and_pickup',measures=[13,14,26],action='Half bars retained as written; repeat counts and first start not inferred.'),
                      dict(kind='primary_vocal_clef',parts=['voice'],action='C1 probable; edition G2 pitches retained as normalized candidates pending independent primary clef review.'),
                      dict(kind='source_layer',action='This is a primary-aligned edition transcription, not an independently adjudicated diplomatic edition. Original pixels and written note values retained; no primary lyric underlay claimed.')])
    (out/'events.json').write_text(json.dumps(dict(metadata=metadata,events=events,grace_notes=graces,measure_coverage=coverage),indent=2),encoding='utf8')
    with (out/'events.csv').open('w',newline='',encoding='utf8') as f:
        rows=[dict(event_id=e['event_id'],part=e['part'],measure=e['measure'],kind=e['kind'],pitches=';'.join(e['normalized']['pitches']),
                   onset_quarters=e['normalized']['onset_quarters'],duration_quarters=e['normalized']['duration_quarters'],strict_pitch_eligible=e['strict_pitch_eligible'],
                   edition_lyric=e['diplomatic']['edition_lyric'],source_system=e['source_system'],source_measure_order_in_system=e['source_measure_order_in_system'],
                   edition_system=e['edition_system'],edition_measure_order_in_system=e['edition_measure_order_in_system']) for e in events]
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for name,data in [('notes',notes),('grace_notes',graces),('diplomatic_notation',[dict(event_id=e['event_id'],notation=e['diplomatic'],primary_path=PRIMARY,primary_bbox=e['primary_bbox'],edition_path=EDITION,edition_bbox=e['edition_bbox']) for e in events])]:
        (out/(name+'.json')).write_text(json.dumps(data,indent=2),encoding='utf8')
    (report/'uncertainties.json').write_text(json.dumps(uncertain,indent=2),encoding='utf8')
    summary=dict(work_id='E191b',measures=26,partial_measures=[13,14],part_measure_records=len(coverage),events=len(events),noteheads=len(notes),
                 grace_notes=len(graces),rests=sum(e['kind']=='rest' for e in events),blank_voice_measures=sum(c['source_state']=='blank_staff' for c in coverage),
                 strict_pitch_noteheads=sum(n['strict_pitch_eligible'] for n in notes),full_event_coverage=True,all_readings_certain=False)
    (report/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
