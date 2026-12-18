import math
import unittest

from neo_dataset_dup_rate_check import neo_dataset_dup_rate_check


class NeoDatasetDupRateCheckTest(unittest.TestCase):
    # 正常系: 0.1 以下なら ok、超えたら問題になる
    def test_ok_and_problem(self):
        self.assertEqual(neo_dataset_dup_rate_check(0.05), {"ok": True, "problems": []})
        self.assertEqual(neo_dataset_dup_rate_check(0.5), {"ok": False, "problems": ["重複が多い"]})

    # 範囲境界: 0.1 は ok、0 と 1 は受け付け、範囲外は ValueError
    def test_boundary(self):
        self.assertEqual(neo_dataset_dup_rate_check(0.1), {"ok": True, "problems": []})
        self.assertEqual(neo_dataset_dup_rate_check(0), {"ok": True, "problems": []})
        self.assertEqual(neo_dataset_dup_rate_check(1), {"ok": False, "problems": ["重複が多い"]})
        for bad in (-0.01, 1.01, math.nan, math.inf):
            with self.assertRaises(ValueError):
                neo_dataset_dup_rate_check(bad)

    # 型エラー: 数値以外と bool は TypeError
    def test_type_error(self):
        for bad in ("0.1", None, True, [0.1]):
            with self.assertRaises(TypeError):
                neo_dataset_dup_rate_check(bad)


if __name__ == "__main__":
    unittest.main()
