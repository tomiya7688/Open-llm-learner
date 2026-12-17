# test_neo_series_check の試験。正常系と拒否系を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_series_check import check_series


# {"責務": {"CheckSeriesTest": "check_series の正常な系列、問題の説明、型違い、空の基準名を確かめる"},
#  "処理": ["基準を含む正常な系列が ok になることを確かめる", "基準の欠落・空の系列・非有限の値が problems に入ることを確かめる", "数でない要素が problems に入ることを確かめる", "型違いと空の基準名が拒否されることを確かめる"]}
class CheckSeriesTest(unittest.TestCase):
    # 正常: 基準を含み、全て有限の数で、空でない系列は ok で problems は空
    def test_valid_series_is_ok(self):
        result = check_series({"base": [0.5, 0.4], "other": [1, 2, 3]}, "base")
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常: 基準名を含まない系列があれば、その説明が problems に入る
    def test_missing_baseline_is_reported(self):
        result = check_series({"other": [1.0]}, "base")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("基準", result["problems"][0])

    # 正常: 空の系列と非有限の値はそれぞれ problems に入る
    def test_empty_and_non_finite_are_reported(self):
        result = check_series({"base": [1.0, float("nan")], "other": []}, "base")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertTrue(any("有限" in p for p in result["problems"]))
        self.assertTrue(any("空" in p for p in result["problems"]))

    # 正常: 数でない要素（文字列や bool）は problems に入る
    def test_non_number_element_is_reported(self):
        result = check_series({"base": ["0.5", True]}, "base")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 拒否: series が dict でない、値が list でない、baseline が str でないと TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            check_series([("base", [1.0])], "base")
        with self.assertRaises(TypeError):
            check_series({"base": (1.0,)}, "base")
        with self.assertRaises(TypeError):
            check_series({"base": [1.0]}, 0)

    # 拒否: 空の基準名は ValueError
    def test_empty_baseline_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_series({"base": [1.0]}, "  ")


if __name__ == "__main__":
    unittest.main()
