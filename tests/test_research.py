import itertools,sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from import_sources import knot_token,runs
from analyze import normalize,holm,best,dtw,alignment,interval_contour
from transcribe_hanac import PARTS
from transcribe_codex import SCORES

class PhysicalMeasurements(unittest.TestCase):
    def test_long_knot_is_one_event(self):
        t=knot_token('5L(18.0,Z),5');self.assertTrue(t['eligible']);self.assertEqual(t['position_cm'],18);self.assertEqual(t['count_or_turns'],5)
    def test_multiple_single_knots_have_no_internal_spacing(self):
        self.assertFalse(knot_token('3S(4.0,Z),300')['eligible'])
    def test_unresolved_group_breaks_run(self):
        ts=[knot_token(x) for x in ['1S(2,Z),100','3S(4,Z),30','1E(10,Z),1']]
        self.assertEqual(list(runs(ts,20)),[])
    def test_out_of_extent_breaks_run(self):
        self.assertEqual(list(runs([knot_token('1E(25,Z),1'),knot_token('1E(30,Z),1')],20)),[])
    def test_zero_and_nan_cannot_be_rhythm(self):
        for a in [[1,0],[1,float('nan')]]:
            with self.assertRaises(ValueError):normalize(a)

class StatisticalTests(unittest.TestCase):
    def test_tempo_invariance(self):
        np.testing.assert_allclose(normalize([2,2,4,2,2,4]),normalize([1,1,2,1,1,2]))
    def test_reverse_search_and_offsets(self):
        target=np.log(normalize([4,2,1]))[None,:]
        d,ki,mi=best(np.array([8,1,2,4,9]),4,target)
        self.assertAlmostEqual(d,0);self.assertEqual(ki,4);self.assertEqual(mi,0)
    def test_holm_known_values(self):np.testing.assert_allclose(holm([.01,.04,.03]),[.03,.06,.06])
    def test_exact_null_accounts_for_reverse_selection(self):
        target=np.log(normalize([1,2,4]))[None,:]
        scores=[best(np.array(p),4,target)[0] for p in itertools.permutations([1,2,4])]
        self.assertEqual(sum(v<1e-10 for v in scores),2)
    def test_alignment_and_dtw(self):
        self.assertEqual(dtw([1,2,3],[1,2,3]),0);self.assertEqual(alignment([1,2],[1,2]),0)
        self.assertEqual(interval_contour([60,62,61,61]),([2,-1,0],[1,-1,0]))
    def test_every_transcribed_bar_sums_to_four(self):
        for voice,bars in PARTS.items():
            self.assertEqual(len(bars),20)
            for b in bars:self.assertEqual(sum(float(t[1:] if t[0] in 'rt' else t) for t in b.split()),4)
    def test_codex_excerpts_preserve_triplets_and_dotted_patterns(self):
        for score in SCORES:
            for voice in ['violin','bass']:
                self.assertEqual(len(score[voice]),7)
                for durations in score[voice]:self.assertAlmostEqual(sum(durations),2)
        self.assertEqual(SCORES[0]['violin'][0],[.25,.75,.25,.75])
        self.assertEqual(SCORES[1]['violin'][0][2:],[1/3]*3)

if __name__=='__main__':unittest.main()
