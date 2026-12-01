"""Negative-control diagnostics; these are not new uncorrected discovery claims."""
from pathlib import Path
import csv,json,zipfile,xml.etree.ElementTree as E
import numpy as np
from analyze import target_windows,best,interval_contour,normalize
ROOT=Path(__file__).resolve().parents[1]

def import_bach():
    path=ROOT/'data/raw/music/bwv269.mxl';z=zipfile.ZipFile(path)
    name=next(n for n in z.namelist() if n.endswith('.xml') and not n.startswith('META-INF'))
    root=E.fromstring(z.read(name));names={p.attrib['id']:p.findtext('part-name') for p in root.findall('./part-list/score-part')};parts=[]
    for part in root.findall('part'):
        events=[];time=0.;div=1.;active_ties={}
        for measure in part.findall('measure'):
            cursor=0.;extent=0.;last_onset=0.
            for item in measure:
                if item.tag=='attributes':div=float(item.findtext('divisions') or div)
                elif item.tag in ('backup','forward'):
                    cursor+=float(item.findtext('duration'))/div*(-1 if item.tag=='backup' else 1)
                elif item.tag=='note':
                    d=float(item.findtext('duration') or 0)/div
                    onset=last_onset if item.find('chord') is not None else cursor
                    if item.find('rest') is None and item.find('pitch') is not None:
                        pitch=item.find('pitch');key=(pitch.findtext('step'),pitch.findtext('octave'),pitch.findtext('alter') or '0',item.findtext('voice') or '1')
                        ties={t.attrib['type'] for t in item.findall('tie')}
                        if 'stop' in ties and key in active_ties:active_ties[key]['duration_beats']+=d
                        else:
                            step={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[key[0]]
                            event=dict(onset_beats=time+onset,duration_beats=d,measure=measure.attrib['number'],pitch_midi=12*(int(key[1])+1)+step+int(key[2]));events.append(event)
                            if 'start' in ties:active_ties[key]=event
                        if 'stop' in ties and 'start' not in ties:active_ties.pop(key,None)
                    if item.find('chord') is None:last_onset=cursor;cursor+=d
                    extent=max(extent,cursor)
            time+=extent
        # Chorale voices are monophonic; fail rather than silently collapse polyphony.
        assert len({e['onset_beats'] for e in events})==len(events)
        parts.append(dict(id='bach:'+part.attrib['id'],song='J. S. Bach, BWV 269',voice=names[part.attrib['id']],period='European Baroque, unrelated control',date='18th century; exact date not established here',source='data/raw/music/bwv269.mxl',events=events))
    (ROOT/'data/processed/unrelated_music.json').write_text(json.dumps(parts,indent=2),encoding='utf8');return parts

def main():
    music=json.loads((ROOT/'data/processed/music.json').read_text(encoding='utf8'));bach=import_bach();seq=json.loads((ROOT/'data/processed/sequences.json').read_text(encoding='utf8'))
    rows=[]
    for n in [4,8,16,32]:
        han,href=target_windows(music,n);other,oref=target_windows(bach,n)
        for s in seq:
            if s['kind']!='individual_knot' or len(s['coordinates'])<n:continue
            d,ki,mi=best(np.diff(s['coordinates']),n,han);bd,bki,bmi=best(np.diff(s['coordinates']),n,other)
            rows.append(dict(sequence_id=s['id'],khipu=s['khipu'],cord=s['cord'],event_count=n,physical_coordinates_cm=s['coordinates'],source=s['source'],andean_corpus_distance=d,bach_distance=bd,closer_to_bach=bd<d,
                             bach_voice=oref[bmi][0]['voice'],bach_measure=oref[bmi][0]['events'][oref[bmi][1]]['measure'],status='descriptive_negative_control; no p value; target search-space sizes differ',andean_corpus_windows=len(href),bach_windows=len(oref)))
    rng=np.random.default_rng(20261130);sim=[]
    for i,value in enumerate(rng.integers(1,10000,size=250)):
        coords=[]
        # Explicit synthetic construction model; not claimed archaeological measurements.
        for place,base in [(3,5.),(2,11.),(1,17.)]:
            digit=int(value//10**place%10);coords.extend(base+np.arange(digit)*.2)
        if value%10:coords.append(24.) # One long units knot regardless of number of turns.
        for n in [4,8,16,32]:
            if len(coords)<n:continue
            target,refs=target_windows(music,n);d,ki,mi=best(np.diff(coords),n,target)
            sim.append(dict(id=f'simulated_decimal_{i}',decoded_value=int(value),coordinates_cm=coords,event_count=n,best_distance=d,status='synthetic_accounting_null_not_real_khipu'))
    # The rhythm model has no color parameter: demonstrate invariance under shuffling,
    # rather than mislabeling an irrelevant color shuffle as independent significance evidence.
    colors=[s.get('color') for s in seq];shuffled=list(colors);rng.shuffle(shuffled)
    color_result=dict(seed=20261130,entries=len(colors),changed=sum(a!=b for a,b in zip(colors,shuffled)),rhythm_scores_invariant_by_construction=True,
                      conclusion='Color is absent from the primary rhythm model. A color-based inferential test remains unperformed; sonification is not a decoder.')
    mapping=[]
    for s in seq:
        if s['kind']!='individual_knot' or len(s['coordinates'])<4:continue
        notes=[(60,62,64,67,69)[int(x//1)%5] for x in s['coordinates']]
        intervals,contour=interval_contour(notes)
        candidates=[]
        for p in music:
            pitched=[e for e in p['events'] if e['pitch_midi'] is not None]
            for start in range(len(pitched)-len(notes)+1):
                target=[e['pitch_midi'] for e in pitched[start:start+len(notes)]];ti,tc=interval_contour(target)
                candidates.append((sum(a!=b for a,b in zip(contour,tc))/len(tc),sum(abs(a-b) for a,b in zip(intervals,ti))/len(ti),p['voice'],pitched[start]['measure']))
        if candidates:
            a=min(candidates);mapping.append(dict(sequence_id=s['id'],rule='floor(height_cm) mod 5 -> C D E G A; experimental arbitrary mapping',pitches=notes,intervals=intervals,contour=contour,best_contour_mismatch=a[0],relative_interval_mae=a[1],voice=a[2],measure=a[3],statistical_status='unvalidated arbitrary sound mapping; no inference'))
    result=dict(unrelated_music_tests=len(rows),closer_to_bach=sum(r['closer_to_bach'] for r in rows),decimal_simulation_tests=len(sim),decimal_exact_short_matches=sum(r['event_count']==4 and r['best_distance']<1e-8 for r in sim),color_control=color_result,
                accounting_khipu_control='Not established as an independent labeled negative-control cohort. Catalog sums and decoded values are retained, but accounting use does not prove absence of music.',rows=rows,decimal_simulations=sim)
    (ROOT/'reports/controls.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    (ROOT/'reports/sound_mapping_diagnostics.json').write_text(json.dumps(mapping,indent=2),encoding='utf8')
    with (ROOT/'reports/controls.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows({k:json.dumps(v) if isinstance(v,list) else v for k,v in r.items()} for r in rows)
    print(json.dumps({k:v for k,v in result.items() if k not in ['rows','decimal_simulations']},indent=2))
if __name__=='__main__':main()
