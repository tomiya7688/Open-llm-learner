# time-aware の分割の試験（U549）。
import json
import unittest

from dataset_split import make_split, split_indices, times_from_jsonl


class TimeSplitTest(unittest.TestCase):
    def test_order_by_time(self):
        times = [5, 1, 9, 3, 7, 2, 8, 4, 6, 10]
        r = split_indices(10, (0.6, 0.2, 0.2), method="time", times=times)
        tr = max(times[i] for i in r["train"])
        va = [times[i] for i in r["validation"]]
        te = [times[i] for i in r["test"]]
        self.assertEqual(len(r["train"]), 6)
        self.assertLess(tr, min(va))
        self.assertLess(max(va), min(te))

    def test_same_time_same_side(self):
        times = [1, 1, 1, 1, 1, 1, 2, 2, 3, 3]
        r = split_indices(10, (0.8, 0.1, 0.1), method="time", times=times)
        side = {}
        for k, idx in r.items():
            for i in idx:
                side.setdefault(times[i], set()).add(k)
        self.assertTrue(all(len(v) == 1 for v in side.values()))
        self.assertEqual(sum(len(v) for v in r.values()), 10)

    def test_iso_and_numeric_strings(self):
        times = ["2024-01-03T00:00:00Z", "2024-01-01", "2024-01-02T00:00:00+00:00", "1704412800"]
        r = split_indices(4, (0.5, 0.25, 0.25), method="time", times=times)
        self.assertEqual(r["train"], [1, 2])

    def test_broken_times_raise(self):
        for bad in (None, "", "abc", float("nan"), True, "inf"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                split_indices(2, method="time", times=[1, bad])

    def test_missing_or_length_mismatch(self):
        with self.assertRaises(ValueError):
            split_indices(3, method="time")
        with self.assertRaises(ValueError):
            split_indices(3, method="time", times=[1, 2])

    def test_ratio_validation_shared(self):
        with self.assertRaises(ValueError):
            split_indices(3, (1, 2), method="time", times=[1, 2, 3])

    def test_make_split_and_jsonl_column(self):
        lines = [json.dumps({"ts": t, "x": i}) for i, t in enumerate([3, 1, 2, 4])]
        times = times_from_jsonl(lines, "ts")
        parts = make_split(lines, (0.5, 0.25, 0.25), method="time", times=times)
        self.assertEqual([json.loads(x)["ts"] for x in parts["train"]], [1, 2])
        self.assertEqual(len(parts["test"]), 1)

    def test_jsonl_errors(self):
        with self.assertRaises(ValueError):
            times_from_jsonl(['{"a":1}'], "ts")
        with self.assertRaises(ValueError):
            times_from_jsonl(["not json"])
        with self.assertRaises(ValueError):
            times_from_jsonl(['{"timestamp":"zzz"}'])

    def test_deterministic_without_seed(self):
        times = list(range(20))
        a = split_indices(20, method="time", times=times, seed=1)
        b = split_indices(20, method="time", times=times, seed=99)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
