# 判断: 純粋関数。副作用なし。
# neo_translate_length_check（U9067）の試験。正常系・境界・型エラーを確かめる。

import unittest

from neo_translate_length_check import neo_translate_length_check


class TestNeoTranslateLengthCheck(unittest.TestCase):
    # 正常系: 上限より短い時は ok で問題は空
    def test_short_is_ok(self):
        self.assertEqual(neo_translate_length_check(10, 100), {"ok": True, "problems": []})

    # 境界: 上限ちょうどは ok、上限を一つ超えると問題が入る
    def test_boundary_equal_is_ok(self):
        self.assertEqual(neo_translate_length_check(100, 100), {"ok": True, "problems": []})

    def test_boundary_over_by_one(self):
        self.assertEqual(
            neo_translate_length_check(101, 100),
            {"ok": False, "problems": ["翻訳元が長すぎる"]},
        )

    # 境界: 長さ 0 と上限 1 の最小値
    def test_boundary_zero_length_and_min_limit(self):
        self.assertTrue(neo_translate_length_check(0, 1)["ok"])
        self.assertFalse(neo_translate_length_check(2, 1)["ok"])

    # 範囲外: 長さが負、上限が 0 以下は ValueError
    def test_value_error(self):
        with self.assertRaises(ValueError):
            neo_translate_length_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_translate_length_check(5, 0)

    # 型エラー: int 以外、bool は TypeError
    def test_type_error(self):
        for bad in [True, False, 1.5, "10", None]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_translate_length_check(bad, 10)
                with self.assertRaises(TypeError):
                    neo_translate_length_check(5, bad)


if __name__ == "__main__":
    unittest.main()
