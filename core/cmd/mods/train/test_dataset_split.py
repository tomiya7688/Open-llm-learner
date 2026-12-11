import tempfile
import unittest

import dataset_split as ds
import split_check


class SplitTest(unittest.TestCase):
    def test_random_partition_and_seed(self):
        a = ds.split_indices(100, seed=3)
        b = ds.split_indices(100, seed=3)
        c = ds.split_indices(100, seed=4)
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        allidx = sum(a.values(), [])
        self.assertEqual(sorted(allidx), list(range(100)))
        self.assertEqual(len(a["train"]), 80)

    def test_stratified_keeps_ratio(self):
        labels = ["a"] * 50 + ["b"] * 50
        idx = ds.split_indices(100, seed=1, method="stratified", labels=labels)
        for k in ds.SPLITS:
            self.assertEqual(len({labels[i] for i in idx[k]}), 2)
        self.assertEqual(sorted(sum(idx.values(), [])), list(range(100)))

    def test_group_no_leak(self):
        groups = [i // 5 for i in range(100)]
        idx = ds.split_indices(100, seed=2, method="group", groups=groups)
        seen = {}
        for k in ds.SPLITS:
            for i in idx[k]:
                self.assertEqual(seen.setdefault(groups[i], k), k)

    def test_errors(self):
        with self.assertRaises(ValueError):
            ds.split_indices(10, ratios=(0, 0, 0))
        with self.assertRaises(ValueError):
            ds.split_indices(10, method="stratified")
        with self.assertRaises(ValueError):
            ds.split_indices(10, method="x")

    def test_passes_split_check(self):
        lines = [f"line {i}" for i in range(50)]
        parts = ds.make_split(lines, seed=5)
        with tempfile.TemporaryDirectory() as d:
            paths = ds.write_splits(parts, d)
            rep = split_check.split_check(paths)
        self.assertTrue(rep["ok"], rep)
        self.assertEqual(sum(rep["counts"].values()), 50)


if __name__ == "__main__":
    unittest.main()
