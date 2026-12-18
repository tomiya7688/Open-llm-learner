# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_seed_check import neo_chat_image_seed_check


class NeoChatImageSeedCheckTest(unittest.TestCase):
    # 正常系: 種 0 は ok
    def test_zero_is_ok(self):
        self.assertEqual(neo_chat_image_seed_check(0), {"ok": True, "problems": []})

    # 境界: 上限 2^32 − 1 は ok
    def test_upper_bound_is_ok(self):
        self.assertTrue(neo_chat_image_seed_check(2**32 - 1)["ok"])

    # 境界: 上限を 1 超えると problems に入る
    def test_over_upper_bound_reports_problem(self):
        result = neo_chat_image_seed_check(2**32)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["種が範囲外"])

    # 境界: 負の種は problems に入る（例外にしない）
    def test_negative_seed_reports_problem(self):
        result = neo_chat_image_seed_check(-1)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["種が範囲外"])

    # 型エラー: None は TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_seed_check(None)

    # 型エラー: float は TypeError
    def test_float_seed_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_seed_check(1.0)

    # 型エラー: bool は int として扱わず TypeError
    def test_bool_seed_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_seed_check(True)


if __name__ == "__main__":
    unittest.main()
