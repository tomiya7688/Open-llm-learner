import unittest

from neo_eval_gap_check import neo_eval_gap_check


class NeoEvalGapCheckTest(unittest.TestCase):
    # 正常系: 範囲の両端と中央は ok にする

    def test_zero_is_ok(self):
        self.assertEqual(neo_eval_gap_check(0.0), {"ok": True, "problems": []})

    def test_middle_is_ok(self):
        self.assertEqual(neo_eval_gap_check(50.5), {"ok": True, "problems": []})

    def test_hundred_is_ok(self):
        self.assertEqual(neo_eval_gap_check(100.0), {"ok": True, "problems": []})

    # 異常系: 範囲外は problems に入れ、型違いは TypeError にする

    def test_negative_is_not_ok(self):
        self.assertEqual(neo_eval_gap_check(-0.01), {"ok": False, "problems": ["差が範囲外"]})

    def test_over_hundred_is_not_ok(self):
        self.assertEqual(neo_eval_gap_check(100.01), {"ok": False, "problems": ["差が範囲外"]})

    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_eval_gap_check("10")

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_eval_gap_check(False)


if __name__ == "__main__":
    unittest.main()
