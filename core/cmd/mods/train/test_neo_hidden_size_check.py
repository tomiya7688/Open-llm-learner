import unittest

from neo_hidden_size_check import neo_hidden_size_check


class NeoHiddenSizeCheckTest(unittest.TestCase):
    # 正常系: 8 の倍数なら ok になることを確認する

    def test_ok_for_multiple_of_eight(self):
        self.assertEqual(neo_hidden_size_check(768), {"ok": True, "problems": []})

    # 範囲境界: 最小値 8 は ok、7 と 9 は問題になることを確認する

    def test_boundaries_around_eight(self):
        self.assertEqual(neo_hidden_size_check(8), {"ok": True, "problems": []})
        self.assertEqual(
            neo_hidden_size_check(7),
            {"ok": False, "problems": ["幅は 8 の倍数にする"]},
        )
        self.assertEqual(
            neo_hidden_size_check(9),
            {"ok": False, "problems": ["幅は 8 の倍数にする"]},
        )

    def test_rejects_values_below_one(self):
        with self.assertRaises(ValueError):
            neo_hidden_size_check(0)

    # 型エラー: bool・float・str を拒否することを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_hidden_size_check(True)
        with self.assertRaises(TypeError):
            neo_hidden_size_check(16.0)
        with self.assertRaises(TypeError):
            neo_hidden_size_check("16")


if __name__ == "__main__":
    unittest.main()
