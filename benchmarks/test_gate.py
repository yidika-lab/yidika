import unittest

import gate


class OverLimit(unittest.TestCase):
    def test_slower_than_the_limit_fails(self):
        self.assertTrue(gate.over_limit(1.2, 1.0, 1.15))

    def test_within_the_limit_passes(self):
        self.assertFalse(gate.over_limit(1.1, 1.0, 1.15))

    def test_runs_under_the_noise_floor_are_ignored(self):
        self.assertFalse(gate.over_limit(0.002, 0.001, 1.15, floor=0.02))


class Check(unittest.TestCase):
    def test_a_different_output_fails_even_when_faster(self):
        failures = gate.check("x", (0.1, 100, {b"1\n"}), (0.2, 100, {b"2\n"}))
        self.assertEqual(failures, ["x: output differs from C"])

    def test_more_memory_than_allowed_fails(self):
        failures = gate.check("x", (0.1, 300, {b"1\n"}), (0.1, 100, {b"1\n"}))
        self.assertEqual(len(failures), 1)
        self.assertIn("KB", failures[0])

    def test_an_output_that_changes_between_runs_fails(self):
        failures = gate.check("x", (0.1, 100, {b"1\n", b"2\n"}), (0.1, 100, {b"1\n"}))
        self.assertEqual(failures, ["x: output differs from C"])


class Interleaved(unittest.TestCase):
    def test_runs_alternate_between_the_two_programs(self):
        order = []

        def run(exe):
            order.append(exe)
            return (1.0, 10, b"x")

        gate.interleaved(run, "yk", "c", 3)
        self.assertEqual(order, ["yk", "c", "yk", "c", "yk", "c"])

    def test_keeps_the_fastest_time_and_the_largest_memory(self):
        samples = {"yk": iter([(0.3, 100, b"a"), (0.2, 120, b"a")]), "c": iter([(0.5, 90, b"a"), (0.4, 80, b"a")])}
        yk, c = gate.interleaved(lambda exe: next(samples[exe]), "yk", "c", 2)
        self.assertEqual(yk, (0.2, 120, {b"a"}))
        self.assertEqual(c, (0.4, 90, {b"a"}))


if __name__ == "__main__":
    unittest.main()
