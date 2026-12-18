import unittest

from neo_top_p_check_u8447 import check_top_p


class TestCheckTopP(unittest.TestCase):
    # 正常系: 0 より大きく 1 以下の値は ok になる

    def test_上限1_0は_ok(self):
        self.assertEqual(check_top_p(1.0), {"ok": True, "problems": []})

    def test_0_9は_ok(self):
        self.assertTrue(check_top_p(0.9)["ok"])

    def test_0_5は_ok(self):
        self.assertTrue(check_top_p(0.5)["ok"])

    def test_非常に小さい正の値は_ok(self):
        self.assertTrue(check_top_p(1e-9)["ok"])

    def test_int_の1は_ok(self):
        self.assertTrue(check_top_p(1)["ok"])

    def test_0_95は_ok(self):
        self.assertTrue(check_top_p(0.95)["ok"])

    def test_0_01は_ok(self):
        self.assertTrue(check_top_p(0.01)["ok"])

    def test_0_999は_ok(self):
        self.assertTrue(check_top_p(0.999)["ok"])

    # 異常系: 範囲外・型違い・非有限値の扱い

    def test_0は_problems_に入る(self):
        result = check_top_p(0)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_0_0は_problems_に入る(self):
        self.assertFalse(check_top_p(0.0)["ok"])

    def test_1_1を超えると_problems_に入る(self):
        self.assertFalse(check_top_p(1.1)["ok"])

    def test_負の値は_problems_に入る(self):
        self.assertFalse(check_top_p(-0.5)["ok"])

    def test_NaNは_problems_に入る(self):
        self.assertFalse(check_top_p(float("nan"))["ok"])

    def test_bool_は_TypeError(self):
        with self.assertRaises(TypeError):
            check_top_p(False)

    def test_文字列は_TypeError(self):
        with self.assertRaises(TypeError):
            check_top_p("0.9")

    def test_None_は_TypeError(self):
        with self.assertRaises(TypeError):
            check_top_p(None)


if __name__ == "__main__":
    unittest.main()
