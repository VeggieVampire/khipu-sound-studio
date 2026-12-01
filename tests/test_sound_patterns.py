import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from search_sound_patterns import canonical_gaps,units,pitched_runs,targets,evaluate,bundles,unpack,permutation_count,unique_permutations,null_test

def music(pitches,durations=None):
    ds=durations or [1]*len(pitches);time=0;ev=[]
    for i,(p,d) in enumerate(zip(pitches,ds)):
        ev.append(dict(pitch_midi=p,duration_beats=d,onset_beats=time,measure=1+i//4));time+=d
    return [dict(id='test',song='Synthetic fixture',voice='test',source='synthetic',events=ev)]

class SoundPatternTests(unittest.TestCase):
    def test_decimal_gaps_do_not_create_false_variation(self):
        np.testing.assert_array_equal(canonical_gaps([20.2,20.3,20.4,20.5]),[.1,.1,.1])
        self.assertFalse(units([[.1,.1,.1]])[1][0])
    def test_both_spacing_pitch_orientations_are_searched(self):
        f=np.ones((5,3));cache=targets(music([60,62,65,69]),4)
        out=evaluate(np.array([1,2,3.5,5.5]),f,4,cache,True)
        a=next(x for x in out if x['rule']=='spacing_to_pitch_level');self.assertAlmostEqual(a['score'],1);self.assertGreater(a['correlation'],0)
        out=evaluate(np.array([5.5,4.5,3,1]),f,4,cache,True)
        a=next(x for x in out if x['rule']=='spacing_to_pitch_level');self.assertAlmostEqual(a['score'],1)
    def test_untranscribed_pitch_breaks_a_music_run(self):
        events=music([60,62,None,65,67])[0]['events']
        self.assertEqual([len(r) for r in pitched_runs(events)],[2,2])
        self.assertNotIn(('pitch_level','raw'),targets([dict(id='x',song='x',voice='x',source='x',events=events)],4))
    def test_holds_are_not_onset_intervals(self):
        p=music([60,62,64,65],[1,3,1,2]);cache=targets(p,4)
        self.assertIn(('hold','raw'),cache)
        # Source onset differences are 1,3,1 but the four source holds include the last 2.
        part,events=cache[('hold','raw')][1][0]
        self.assertEqual([e['duration_beats'] for e in events],[1,3,1,2])
    def test_twist_mapping_is_discrete_and_global(self):
        f=np.array([[1,1,-1],[1,1,1],[1,1,-1],[1,1,1]],float)
        out=evaluate(np.array([1,1,1]),f,4,targets(music([60,60,62,62]),4),True)
        a=next(x for x in out if x['rule']=='knot_twist_to_pitch_direction')
        self.assertEqual(a['score'],1)
        actual=[a['twist_mapping']['S' if x==-1 else 'Z'] for x in a['feature_values']]
        self.assertEqual(actual,a['target_values'])
        self.assertEqual(a['score_kind'],'fraction_of_pitch_directions_agreeing')
    def test_reverse_twist_uses_destination_knot(self):
        # Reverse traversal destinations must be knots 2,1,0, not knots 3,2,1.
        f=np.array([[1,1,-1],[1,1,-1],[1,1,1],[1,1,-1]],float)
        result=evaluate(np.array([1,2,3]),f,4,targets(music([60,62,62,62]),4),True)
        a=next(x for x in result if x['rule']=='knot_twist_to_pitch_direction')
        self.assertTrue(a['reverse']);self.assertEqual(a['feature_values'],[1,-1,-1]);self.assertEqual(a['score'],1)
    def test_nulls_keep_gap_feature_bundles_and_last_knot(self):
        g=np.array([1,2,3.]);f=np.array([[4,2,-1],[8,4,1],[2,1,np.nan],[9,4.5,-1]])
        bs=bundles(g,f,2);gg,ff=unpack(bs[::-1],f[-1])
        np.testing.assert_allclose(gg,[3,1,2]);np.testing.assert_allclose(ff[:,0],[2,4,8,9]);self.assertTrue(np.isnan(ff[0,2]))
        self.assertEqual(permutation_count(['a','a','b']),3);self.assertEqual(len(list(unique_permutations(['a','a','b']))),3)
    def test_futility_never_reports_a_small_p_value(self):
        g=np.array([1,2,3,4.]);f=np.ones((5,3));cache=targets(music([60,62,64,65]),4)
        r=null_test(g,f,4,cache,0.,1,123,1761,budget=65535,exact_cap=0)
        self.assertEqual(r['method'],'conservative_futility_screen');self.assertEqual(r['p_conservative'],1)
        self.assertGreater(r['fixed_budget_p_lower_bound'],.05/1761)

if __name__=='__main__':unittest.main()
