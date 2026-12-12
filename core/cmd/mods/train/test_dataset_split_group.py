# project・repository 単位の分割の試験（U732）。
# {"責務":{"module":"同じ group の行が別々の側に入らないこと、seed での再現、空の group の拒否を確かめる"}}
import json
import unittest

import dataset_split as ds


# {"責務":{"DatasetSplitGroupTest":"group 単位（project・repository）の分割の試験群"}}
class DatasetSplitGroupTest(unittest.TestCase):
    # {"責務":{"_data":"12 個の group に 3 行ずつの列を作る"},"戻り値":"(行数, group 列)"}
    def _data(self):
        groups = [f"g{i % 12}" for i in range(36)]
        return len(groups), groups

    # {"責務":{"test_same_group_same_side":"project・repository のどちらでも、同じ group が一つの側にだけ入ることを確かめる"}}
    def test_same_group_same_side(self):
        n, groups = self._data()
        for method in ("project", "repository"):
            with self.subTest(method=method):
                r = ds.split_indices(n, seed=3, method=method, groups=groups)
                side = {}
                for k in ds.SPLITS:
                    for i in r[k]:
                        self.assertEqual(side.setdefault(groups[i], k), k)
                self.assertEqual(sorted(i for k in ds.SPLITS for i in r[k]), list(range(n)))

    # {"責務":{"test_seed_reproducible":"同じ seed で同じ結果、seed を変えると変わりうることを確かめる"}}
    def test_seed_reproducible(self):
        n, groups = self._data()
        a = ds.split_indices(n, seed=5, method="project", groups=groups)
        self.assertEqual(a, ds.split_indices(n, seed=5, method="project", groups=groups))
        self.assertEqual(a, ds.split_indices(n, seed=5, method="group", groups=groups))
        self.assertTrue(any(ds.split_indices(n, seed=s, method="project", groups=groups) != a for s in range(6, 16)))

    # {"責務":{"test_empty_group_rejected":"空・None・空白・bool の group を拒否することを確かめる"}}
    def test_empty_group_rejected(self):
        for bad in ("", "  ", None, True, 1.5, ["a"]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                ds.split_indices(3, method="repository", groups=["a", bad, "b"])

    # {"責務":{"test_missing_or_length_mismatch":"groups が無い・行数と違う時に ValueError になることを確かめる"}}
    def test_missing_or_length_mismatch(self):
        for g in (None, ["a"]):
            with self.assertRaises(ValueError):
                ds.split_indices(3, method="project", groups=g)

    # {"責務":{"test_from_jsonl_and_make_split":"JSON Lines から列を取り出して make_split に渡せることを確かめる"}}
    def test_from_jsonl_and_make_split(self):
        lines = [json.dumps({"repository": f"r{i % 5}", "x": i}) for i in range(20)]
        groups = ds.groups_from_jsonl(lines, "repository")
        parts = ds.make_split(lines, method="repository", groups=groups, seed=1)
        where = {}
        for k, rows in parts.items():
            for ln in rows:
                self.assertEqual(where.setdefault(json.loads(ln)["repository"], k), k)
        self.assertEqual(sum(len(v) for v in parts.values()), 20)
        with self.assertRaises(ValueError):
            ds.groups_from_jsonl(['{"a":1}'], "repository")
        with self.assertRaises(ValueError):
            ds.groups_from_jsonl(["x"], "repository")
        with self.assertRaises(ValueError):
            ds.groups_from_jsonl(["[1]"], "repository")


if __name__ == "__main__":
    unittest.main()
