"""Run from the repo root: python3 -m unittest discover -s src/example"""
import copy, json, pathlib, random, subprocess, sys, tempfile, unittest
import compare_patterns as c

HERE = pathlib.Path(__file__).parent
DATA = json.loads((HERE / "designs.json").read_text(encoding="utf-8"))
step = lambda **k: {**c.DEFAULTS, "name": "s", "right": .95, **k}
design = lambda *steps, same=0.5: {"prices": {"in": 2, "out": 10}, "same": same, "designs": [{"name": "d", "steps": list(steps)}]}


class Votes(unittest.TestCase):
    def test_one_vote_changes_nothing(self):
        self.assertAlmostEqual(c.vote(.9, 1, 0), .9)

    def test_three_independent_votes(self):
        self.assertAlmostEqual(c.vote(.9, 3, 0), .9**3 + 3 * .9**2 * .1)

    def test_votes_that_always_agree_are_worth_one(self):
        self.assertAlmostEqual(c.vote(.9, 9, 1), .9)

    def test_voting_makes_a_bad_step_worse(self):
        self.assertLess(c.vote(.4, 5, 0), .4)


class Steps(unittest.TestCase):
    def test_no_check(self):
        r = c.run_step(step(), .5)
        self.assertAlmostEqual(r["right"], .95); self.assertAlmostEqual(r["wrong"], .05); self.assertAlmostEqual(r["person"], 0)

    def test_perfect_check_leaves_no_unnoticed_error(self):
        r = c.run_step(step(catch=1, retries=2), 0)
        self.assertAlmostEqual(r["wrong"], 0); self.assertAlmostEqual(r["right"], 1 - .05**3); self.assertAlmostEqual(r["tries"], 1 + .05 + .05**2)

    def test_retry_is_useless_if_the_mistake_always_repeats(self):
        r = c.run_step(step(catch=1, retries=3), 1)
        self.assertAlmostEqual(r["right"], .95); self.assertAlmostEqual(r["person"], .05)

    def test_nothing_gets_lost(self):
        for k in (dict(catch=.8, alarm=.1, retries=2), dict(votes=5, catch=.3, alarm=.5), dict(right=0, catch=.5, retries=1), dict(right=1, alarm=1)):
            r = c.run_step(step(**k), .4)
            self.assertAlmostEqual(r["right"] + r["wrong"] + r["person"], 1)

    def test_matches_a_simulation(self):
        rng, s, n, same = random.Random(7), step(right=.7, catch=.6, alarm=.1, retries=2), 60000, .5
        got = {"right": 0, "wrong": 0, "person": 0}; tries = 0
        for _ in range(n):
            stuck = False
            for left in (2, 1, 0):
                tries += 1
                good = not (stuck and rng.random() < same) and rng.random() < .7
                if rng.random() >= (.1 if good else .6):
                    got["right" if good else "wrong"] += 1; break
                stuck = not good
            else:
                got["person"] += 1
        r = c.run_step(s, same)
        for k, v in got.items():
            self.assertAlmostEqual(v / n, r[k], delta=.01)
        self.assertAlmostEqual(tries / n, r["tries"], delta=.02)


class Designs(unittest.TestCase):
    def test_steps_multiply(self):
        r = c.compare(design(*[step()] * 5))[0]
        self.assertAlmostEqual(r["right"], .95**5); self.assertAlmostEqual(r["wrong"], 1 - .95**5)

    def test_steps_in_a_group_run_together(self):
        a = [step(seconds=4, group="g"), step(seconds=9, group="g"), step(seconds=1)]
        self.assertAlmostEqual(c.compare(design(*a))[0]["seconds"], 10)

    def test_cost(self):
        r = c.compare(design(step(**{"in": 1000, "out": 100, "votes": 3, "calls": 2})))[0]
        self.assertAlmostEqual(r["calls"], 6); self.assertAlmostEqual(r["cost"], 6 * (1000 * 2 + 100 * 10) / 1e6)

    def test_bad_input_is_an_error(self):
        for bad in (design(step(right=95)), design(step(votes=2)), design(step(retries=.5)), design({"name": "x"}), design(step(cacth=.5)), design(), design(step(), same=2), {**design(step()), "designs": []}):
            with self.assertRaises(ValueError):
                c.compare(bad)


class Example(unittest.TestCase):
    def test_the_numbers_in_the_playbook(self):
        got = {r["name"]: [round(1000 * r[k]) for k in ("right", "wrong", "person", "cost")] for r in c.compare(DATA)}
        self.assertEqual(got, {"One call": [800, 200, 0, 37], "Fixed chain": [774, 226, 0, 57], "Chain, three votes per step": [865, 135, 0, 171], "Chain, code checks each step": [847, 65, 88, 60],
                               "Tool loop": [735, 265, 0, 242], "Manager and workers": [698, 302, 0, 121], "Manager and workers, checked": [792, 86, 121, 128]})


class Commands(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run([sys.executable, str(HERE / "compare_patterns.py"), *map(str, args)], capture_output=True, text=True)

    def test_report_and_steps(self):
        self.assertIn("Chain, code checks each step", self.run_script().stdout)
        self.assertIn("Manager plans the work", self.run_script("--steps").stdout)

    def test_a_broken_file_gives_a_short_message(self):
        with tempfile.TemporaryDirectory() as t:
            f = pathlib.Path(t) / "my.json"; f.write_text(json.dumps(design(step(right=95))), encoding="utf-8")
            r = self.run_script("--data", f)
            self.assertEqual((r.returncode, "Traceback" in r.stderr), (1, False))


if __name__ == "__main__":
    unittest.main()
