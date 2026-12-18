# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_count_check import neo_chat_image_count_check


class NeoChatImageCountCheckTest(unittest.TestCase):
    # 正常系: 枚数が上限以下なら ok
    def test_within_limit_is_ok(self):
        self.assertEqual(neo_chat_image_count_check(2, 4), {"ok": True, "problems": []})

    # 境界: 枚数が上限と同じなら ok
    def test_equal_to_limit_is_ok(self):
        self.assertTrue(neo_chat_image_count_check(4, 4)["ok"])

    # 境界: 上限を 1 枚超えると問題になる
    def test_over_limit_reports_problem(self):
        result = neo_chat_image_count_check(5, 4)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["添付が多すぎる"])

    # 境界: 枚数 0 は下限として受け入れる
    def test_zero_count_is_ok(self):
        self.assertTrue(neo_chat_image_count_check(0, 1)["ok"])

    # 型エラー: 枚数が str なら TypeError
    def test_str_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_count_check("1", 4)

    # 型エラー: 枚数が bool なら TypeError
    def test_bool_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_count_check(False, 4)

    # 値エラー: 枚数が負なら ValueError
    def test_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_count_check(-1, 4)

    # 値エラー: 上限が 0 なら ValueError
    def test_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_count_check(1, 0)


if __name__ == "__main__":
    unittest.main()
