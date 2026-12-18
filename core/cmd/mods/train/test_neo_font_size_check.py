import json
import unittest

from neo_font_size_check import neo_font_size_check


class TestNeoFontSizeCheck(unittest.TestCase):
    # 正常系

    def test_ok_下限の十は通る(self):
        self.assertEqual(neo_font_size_check(10), {"ok": True, "problems": []})

    def test_ok_上限の三十二は通る(self):
        self.assertTrue(neo_font_size_check(32)["ok"])

    def test_ok_中間の十六は通る(self):
        self.assertTrue(neo_font_size_check(16)["ok"])

    def test_ok_下限の一つ上の十一は通る(self):
        self.assertTrue(neo_font_size_check(11)["ok"])

    def test_ok_上限の一つ下の三十一は通る(self):
        self.assertTrue(neo_font_size_check(31)["ok"])

    def test_ok_問題の一覧は空になる(self):
        self.assertEqual(neo_font_size_check(20)["problems"], [])

    def test_ok_結果はjsonで表せる(self):
        result = neo_font_size_check(24)
        self.assertEqual(json.loads(json.dumps(result)), result)

    def test_ok_同じ入力は同じ結果になる(self):
        self.assertEqual(neo_font_size_check(12), neo_font_size_check(12))

    # 異常系

    def test_err_九は問題になる(self):
        result = neo_font_size_check(9)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_err_三十三は問題になる(self):
        self.assertFalse(neo_font_size_check(33)["ok"])

    def test_err_零は問題になる(self):
        self.assertFalse(neo_font_size_check(0)["ok"])

    def test_err_負の値は問題になる(self):
        self.assertFalse(neo_font_size_check(-5)["ok"])

    def test_err_範囲外の問題は文言が一定になる(self):
        self.assertEqual(
            neo_font_size_check(40)["problems"],
            ["文字サイズは 10 以上 32 以下にしてください"],
        )

    def test_err_浮動小数は型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_font_size_check(12.0)

    def test_err_真偽値は型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_font_size_check(True)

    def test_err_文字列は型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_font_size_check("12")


if __name__ == "__main__":
    unittest.main()
