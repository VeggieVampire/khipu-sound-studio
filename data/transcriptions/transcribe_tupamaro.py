"""Source-linked Tupamaro transcription. Does not write shared datasets.

Quarter-note units are a normalization convention, not ancient performance
durations. Diplomatic source status, spelling and alternatives remain separate.
"""
from pathlib import Path
from fractions import Fraction as F
import csv,json,hashlib

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'data/transcriptions/E188'
REPORT=ROOT/'reports/transcription/E188'
PRIMARY='data/raw/music/RBD/II_0344_0194.jpg'
EDITION='data/raw/music/Tupamaro_E188_reproduction.jpg'
Q=['1/4','3/4','1/4','3/4']
EVEN=['1/4','1/4','1/4','1/4','1']
VIOLIN={
 1:(['E5','B4','E5','B4'],Q),
 2:(['F#5','D#5','E5','F#5','E5'],EVEN),
 3:(['E5','B4','E5','B4'],Q),
 4:(['F#5','D#5','E5','F#5','E5'],EVEN),
 5:(['B5','G5','B5','G5'],Q),
 6:(['A5','F#5','G5','A5','G5'],EVEN),
 7:(['G5','E5','G5','E5'],Q),
 8:(['F#5','D#5','E5','F#5','E5'],EVEN),
}
BASS={1:['E3','E3'],2:['B3','E3'],3:['E3','E3'],4:['B3','E3'],5:['E3','E3'],6:['B2','E3'],7:['E3','E3'],8:['B2','E3']}
PRIMARY_BARS=[280,395,526,622,733,863,976,1081,1206]
EDITION_BARS=[90,155,217,277,345,405,472,539]

def midi(name):
    letter=name[0];octave=int(name[-1]);alter=1 if '#' in name else (-1 if 'b' in name else 0)
    return 12*(octave+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[letter]+alter

def written_duration(value):
    return {'1/4':dict(type='16th',dots=0),'3/4':dict(type='eighth',dots=1),'1':dict(type='quarter',dots=0)}[value]

def source_box(part,bar):
    y={'violin':(265,350),'bass':(465,540),'voice':(375,445)}[part]
    return [PRIMARY_BARS[bar-1],y[0],PRIMARY_BARS[bar],y[1]]

def edition_box(part,bar):
    if bar<=7:
        y={'violin':(18,63),'bass':(103,134),'voice':(68,97)}[part]
        return [EDITION_BARS[bar-1],y[0],EDITION_BARS[bar],y[1]]
    y={'violin':(150,185),'bass':(234,259),'voice':(196,221)}[part]
    return [45,y[0],120,y[1]]

def main():
    OUT.mkdir(parents=True,exist_ok=True);REPORT.mkdir(parents=True,exist_ok=True)
    events=[];measures=[];uncertainties=[]
    for part in ['violin','bass','voice']:
        for bar in range(1,9):
            measure=dict(work_id='E188',part=part,measure=bar,source_folio='E188',source_system=1,
                         meter='2/4',key_signature=dict(sharps=['F']),tempo_text='Alegro.',
                         primary_path=PRIMARY,primary_bbox=source_box(part,bar),edition_path=EDITION,edition_bbox=edition_box(part,bar),
                         source_state='blank_staff' if part=='voice' else 'notated',normalized_span_quarters='2',
                         explicit_rest=False if part=='voice' else None)
            measures.append(measure)
            if part=='voice':continue # Do not turn blank source staves into explicit rests.
            pitches,durations=VIOLIN[bar] if part=='violin' else (BASS[bar],['1','1'])
            offset=F(0)
            for i,(pitch,duration) in enumerate(zip(pitches,durations)):
                uncertain=part=='violin' and pitch=='D#5'
                accidental='sharp' if pitch=='D#5' else None
                uid=f'E188:{part}:m{bar}:e{i+1}'
                event=dict(event_id=uid,work_id='E188',part=part,measure=bar,event_in_measure=i+1,kind='note',
                           onset_quarters=str(F((bar-1)*2)+offset),measure_offset_quarters=str(offset),duration_quarters=duration,
                           pitch_normalized=pitch,pitch_midi=midi(pitch),pitch_diatonic=pitch.replace('#',''),
                           accidental_edition=accidental,accidental_primary='unclear' if uncertain else None,
                           key_accidental='sharp' if pitch.startswith('F') else None,
                           written_duration=written_duration(duration),tuplet=None,tie_start=False,tie_stop=False,
                           pitch_status='secondary_sharp_primary_glyph_uncertain' if uncertain else 'primary_and_edition_checked',
                           strict_pitch_eligible=not uncertain,
                           primary_pitch_candidates=['D5','D#5'] if uncertain else [pitch],
                           primary_path=PRIMARY,primary_bbox=source_box(part,bar),edition_path=EDITION,edition_bbox=edition_box(part,bar),
                           source_system=1,source_folio='E188',reading_note='Rhythm and diatonic placement checked against original plate; Palmiero explicit D-sharp retained as an editorially supported candidate, not silently asserted as certain manuscript accidental.' if uncertain else '')
                events.append(event);offset+=F(duration)
                if uncertain:uncertainties.append(dict(id=f'U-E188-accidental-m{bar}',event_ids=[uid],issue='Primary accidental glyph not confidently distinguished at archived resolution',
                                                     primary_reading_candidates=['D natural','D sharp'],edition_reading='D sharp',normalized_choice='D#5',
                                                     action='Excluded from strict absolute-pitch comparisons; contour/rank may be used only if invariant over alternatives',source_bbox=source_box(part,bar)))
            assert offset==2,(part,bar,offset)
    uncertainties.extend([
      dict(id='U-E188-vocal-blank',measures=list(range(1,9)),part='voice',issue='Primary vocal staff is blank, not an explicit sequence of rests. Palmiero prints editorial bracketed silence.',action='Recorded as blank measures; no invented rest events.'),
      dict(id='U-E188-voice-clef',part='voice',issue='Original vocal clef not yet resolved for later sung passages; modern edition uses G2.',action='No vocal pitches inferred from the present blank excerpt.'),
    ])
    result=dict(work_id='E188',title_manuscript='Tonada el tupamaro. Caxamarca.',piece_extent_estimate=34,
                completion_status='source_checked_passage_m1_to_m8_only',full_piece_complete=False,
                normalization=dict(time_unit='quarter note',meter='2/4',source_pitch_not_equal_temperament_claim=True,repeat_policy='written order only, no unfolding',
                                   voices=['violin','voice','bass'],clefs=dict(violin='G2',bass='F4',voice='primary unresolved; edition G2')),
                events=events,measures=measures)
    (OUT/'events.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    cols=['event_id','work_id','part','measure','event_in_measure','kind','onset_quarters','measure_offset_quarters','duration_quarters','pitch_normalized','pitch_midi','pitch_diatonic','accidental_edition','accidental_primary','key_accidental','pitch_status','strict_pitch_eligible','primary_path','source_system','source_folio']
    with (OUT/'events.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader();w.writerows(events)
    (OUT/'measure_coverage.json').write_text(json.dumps(measures,indent=2),encoding='utf8')
    (REPORT/'uncertainties.json').write_text(json.dumps(uncertainties,indent=2),encoding='utf8')
    manifest=[]
    for rel,url,role in [(PRIMARY,'https://imagenes.patrimonionacional.es/iiif/2/II_00343-351%2FII_344%2FII_0344_0194.jpg/full/full/0/default.jpg','primary manuscript, Real Biblioteca II/344 E188'),
                         (EDITION,'https://www.scielo.cl/fbpe/img/rmusic/v65n216/fig02-01.jpg','Palmiero2011 example1, complete edited score; distinct from diplomatic manuscript'),
                         ('data/raw/music/RBD/II_0344_0197.jpg','https://imagenes.patrimonionacional.es/iiif/2/II_00343-351%2FII_344%2FII_0344_0197.jpg/full/full/0/default.jpg','primary manuscript E191, second Tupamaro work in lower half'),
                         ('data/raw/music/Tuppamaro_E191b_reproduction.jpg','https://www.scielo.cl/fbpe/img/rmusic/v65n216/fig02-02.jpg','Palmiero2011 example2')]:
        data=(ROOT/rel).read_bytes();manifest.append(dict(path=rel,url=url,role=role,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),
                                                       input_commit='6351ebbc837f64985bb97f5a12c3a1bfffacbfbb',source_repository='C:/Users/farro/OneDrive/Documents/ChatGPT/Khipu Musical Pattern Analysis',
                                                       copied_uncommitted_input=False,rights='Original source notices retained; no additional publication or relicensing asserted'))
    (ROOT/'data/transcriptions/source_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print(json.dumps(dict(events=len(events),measures=len(measures),strict_pitched_events=sum(e['strict_pitch_eligible'] for e in events),uncertainties=len(uncertainties)),indent=2))

if __name__=='__main__':main()
