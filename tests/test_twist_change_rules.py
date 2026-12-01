import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from test_twist_changes import changes,evaluate,permutations

class TwistChangeTests(unittest.TestCase):
    def test_changes_are_between_twists(self):
        self.assertEqual(changes(list('SSZZS')).tolist(),[0,1,0,-1])

    def test_direction_match_does_not_require_equal_interval_sizes(self):
        target=[dict(directions=[0,0,-1,0,1,0,0])]
        result=evaluate(list('SSSZZSSS'),8,target,True)
        self.assertEqual(result['change_means_change']['hits'],7)
        self.assertEqual(result['S_high_Z_low']['hits'],7)
        self.assertEqual(result['S_high_Z_low']['predicted'],[0,0,-1,0,1,0,0])

    def test_every_switch_does_not_match_repeated_notes(self):
        target=[dict(directions=[0,-1,0,-1,0,-1,0])]
        result=evaluate(list('SZSZSZSZ'),8,target)
        self.assertEqual(result['change_means_change']['hits'],3)

    def test_exact_order_space_preserves_counts(self):
        orders=list(permutations(list('SSSZZSSS')))
        self.assertEqual(len(orders),28)
        self.assertEqual(len(set(orders)),28)
        self.assertTrue(all(x.count('Z')==2 for x in orders))

if __name__=='__main__':unittest.main()
