import unittest

from neo_tooltip_len_check import neo_tooltip_len_check


class NeoTooltipLenCheckTest(unittest.TestCase):
    # 正常系: 上限以下なら ok を確認する

    def test_within_limit_is_ok(self):
        self.assertEqual(neo_tooltip_len_check("保存", 4), {"ok": True, "problems": []})

    def test_exact_limit_is_ok(self):
        self.assertTrue(neo_tooltip_len_check("abcd", 4)["ok"])

    # 拒否系: 上限超えは problems に理由を入れ、型違いと範囲外は例外にする

    def test_over_limit_returns_problems(self):
        result = neo_tooltip_len_check("abcde", 4)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_tooltip_len_check(None, 4)
        with self.assertRaises(TypeError):
            neo_tooltip_len_check("abc", True)
        with self.assertRaises(TypeError):
            neo_tooltip_len_check("abc", 4.0)

    def test_rejects_limit_below_one(self):
        with self.assertRaises(ValueError):
            neo_tooltip_len_check("abc", 0)


if __name__ == "__main__":
    unittest.main()
