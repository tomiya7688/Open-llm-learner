import unittest

from neo_shuffle_seed_check import neo_shuffle_seed_check


class NeoShuffleSeedCheckTest(unittest.TestCase):
    # 正常系: 範囲内のシードは ok になることを確認する

    def test_ok_for_typical_seed(self):
        self.assertEqual(neo_shuffle_seed_check(42), {"ok": True, "problems": []})

    # 範囲境界: 0 と 2147483647 は ok、その外側は問題とする

    def test_boundaries(self):
        self.assertTrue(neo_shuffle_seed_check(0)["ok"])
        self.assertTrue(neo_shuffle_seed_check(2147483647)["ok"])
        self.assertEqual(
            neo_shuffle_seed_check(-1),
            {"ok": False, "problems": ["シードの範囲外"]},
        )
        self.assertEqual(
            neo_shuffle_seed_check(2147483648),
            {"ok": False, "problems": ["シードの範囲外"]},
        )

    # 拒否系: 型違い（bool・float・str）を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_shuffle_seed_check(True)
        with self.assertRaises(TypeError):
            neo_shuffle_seed_check(1.0)
        with self.assertRaises(TypeError):
            neo_shuffle_seed_check("1")


if __name__ == "__main__":
    unittest.main()
