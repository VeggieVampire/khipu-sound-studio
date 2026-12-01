"""Trace all reported alignments to recorded coordinates and score events."""
import json,csv,hashlib
from fractions import Fraction as F
from pathlib import Path
from fixed_complementary import direction

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'reports/fixed_complementary'
def load(name):return json.loads((OUT/name).read_text(encoding='utf8'))

def main():
    summary=load('summary.json');matches=load('matches.json');constants=load('constant_matches.json');other=load('unrelated_matches.json')
    seq={s['id']:s for s in json.loads((ROOT/'data/processed/sequences.json').read_text())}
    khipus=json.loads((ROOT/'data/processed/khipus.json').read_text())
    cords={(k['id'],c['id']):c for k in khipus for c in k['cords']}
    music={p['id']:p for p in json.loads((ROOT/'data/processed/music.json').read_text())+json.loads((ROOT/'data/processed/unrelated_music.json').read_text())}
    for r in matches+constants+other:
        n=r['event_count'];tr=seq[r['timing_run']];pr=seq[r['pitch_run']]
        coords=list(map(lambda v:F(str(v)),tr['coordinates'][r['timing_start']:r['timing_start']+n]))
        gaps=[b-a for a,b in zip(coords,coords[1:])]
        if r['timing_reverse']:gaps=gaps[::-1]
        assert gaps==list(map(F,r['physical_gaps_cm']))
        lookup={a['raw']:a for a in cords[r['khipu'],r['pitch_cord']]['knots']}
        twists=[lookup[t]['twist'] for t in pr['tokens'][r['pitch_start']:r['pitch_start']+n]]
        if r['pitch_reverse']:twists=twists[::-1]
        assert twists==r['pitch_twists']
        assert list(direction(twists))==r['predicted_directions']
        target=r['target'];source=music[target['part_id']]['events'][target['start_index']:target['start_index']+n]
        assert source==target['events']
        pitches=[e['pitch_midi'] for e in source]
        assert all(v is not None for v in pitches)
        dirs=[(b>a)-(b<a) for a,b in zip(pitches,pitches[1:])]
        assert dirs==r['predicted_directions']
        onset=list(map(lambda e:F(str(e['onset_beats'])),source))
        mg=[b-a for a,b in zip(onset,onset[1:])]
        assert [F(r['beats_per_cm'])*g for g in gaps]==mg
        assert any(dirs)==target['informative']
        if r in matches:assert any(dirs)
        for test in r['magnitude_tests'].get('tests',[]):
            exact=all(F(test['scale'])*F(a)==b for a,b in zip(test['weights'],test['semitones']))
            assert exact==test['exact_one_scale']
    audit=list(csv.DictReader((OUT/'all_pair_outcomes.csv').open(encoding='utf8')))
    assert len(audit)==summary['all_adjacent_pairs']
    assert sum(r['eligible']=='True' for r in audit)==summary['eligible_pairs']
    assert len({r['pair_id'] for r in matches})==summary['observed']['matching_pairs']
    assert max([r['event_count'] for r in matches]+[0])==summary['observed']['longest']
    assert all(r['failure_or_result'] and (r['longest_historical']=='0')==(r['failure_or_result']!='matched') for r in audit)
    nulls=load('nulls.json')
    for null in nulls:
        assert len(null['statistics'])==null['draws']
        for key,value in null['p_values'].items():
            expected=(1+sum(s[key]>=summary['observed'][key] for s in null['statistics']))/(null['draws']+1)
            assert value==expected
    for row in load('input_hashes.json'):
        assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
    assert all(not r['matches_seed_duration_1_1_1_2'] for r in load('third_cord_duration_check.json'))
    print(json.dumps(dict(status='passed',historical_alignments=len(matches),constant_alignments=len(constants),unrelated_alignments=len(other),
                          pair_outcomes=len(audit),null_replicates=sum(n['draws'] for n in nulls),input_hashes=5),indent=2))

if __name__=='__main__':main()
