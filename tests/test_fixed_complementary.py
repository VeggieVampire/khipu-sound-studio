import sys,unittest
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from fixed_complementary import direction,source_features,evaluate_pair,permute_run,magnitude_tests

def knot(twist,count=1,typ='E'):
    return dict(twist=twist,count_or_turns=count,type=typ,raw=f'{count}{typ}:{twist}')

class FixedComplementaryTests(unittest.TestCase):
    def test_polarity_is_fixed(self):
        self.assertEqual(direction(list('SZZS')),(-1,0,1))
        self.assertEqual(direction(list('ZSSZ')),(1,0,-1))
        self.assertIsNone(direction(list('SZUS')))

    def test_exact_timing_and_direction_required_together(self):
        t=dict(id='timing',gaps=[F('0.4')]*3,attrs=[knot('S')]*4)
        p=dict(id='pitch',gaps=[F(1)]*3,attrs=[knot(s) for s in 'SZZS'])
        features={('K','a'):[source_features(t)],('K','b'):[source_features(p)]}
        pair=dict(a_key=('K','a'),b_key=('K','b'))
        index={(4,(-1,0,1),(F(1),F(1),F(1))):[{}]}
        self.assertEqual(evaluate_pair(pair,features,index)[0],4)
        wrong={(4,(1,0,-1),(F(1),F(1),F(1))):[{}]}
        self.assertEqual(evaluate_pair(pair,features,wrong)[0],0)
        unequal={(4,(-1,0,1),(F(1),F(2),F(1))):[{}]}
        self.assertEqual(evaluate_pair(pair,features,unequal)[0],0)

    def test_four_knots_cannot_extend_to_five(self):
        run=dict(id='x',gaps=[F(1)]*3,attrs=[knot('S')]*4)
        features=source_features(run)
        self.assertIn(4,features)
        self.assertNotIn(5,features)

    def test_joint_null_preserves_bundles_and_final_knot(self):
        run=dict(id='x',gaps=[F(1),F(2),F(3)],attrs=[knot('S'),knot('Z',2,'L'),knot('Z',3,'L'),knot('S')])
        shuffled=permute_run(run,np.random.default_rng(19),1)
        original=Counter((g,a['raw']) for g,a in zip(run['gaps'],run['attrs'][:-1]))
        result=Counter((g,a['raw']) for g,a in zip(shuffled['gaps'],shuffled['attrs'][:-1]))
        self.assertEqual(original,result)
        self.assertEqual(sum(run['gaps']),sum(shuffled['gaps']))
        self.assertEqual(run['attrs'][-1],shuffled['attrs'][-1])

    def test_turn_counts_do_not_explain_seed_interval_sizes(self):
        t=dict(attrs=[knot('S')]*4)
        p=dict(attrs=[knot('S'),knot('Z',2,'L'),knot('Z',2,'L'),knot('S')])
        tests=magnitude_tests(t,p,dict(pitches=[62,60,60,65]))['tests']
        self.assertFalse(any(r['exact_one_scale'] for r in tests))

if __name__=='__main__':unittest.main()
