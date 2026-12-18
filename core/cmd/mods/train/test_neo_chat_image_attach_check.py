# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_attach_check import neo_chat_image_attach_check


class NeoChatImageAttachCheckTest(unittest.TestCase):
    # 正常系: 上限以下なら ok になり、問題は空
    def test_within_limit_is_ok(self):
        self.assertEqual(neo_chat_image_attach_check(100, 1000), {"ok": True, "problems": []})

    # 境界: 大きさが上限と同じなら ok
    def test_equal_to_limit_is_ok(self):
        self.assertTrue(neo_chat_image_attach_check(1000, 1000)["ok"])

    # 境界: 上限を 1 バイトでも超えると問題になる
    def test_over_limit_reports_problem(self):
        result = neo_chat_image_attach_check(1001, 1000)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["画像が大きすぎる"])

    # 境界: 大きさ 0 は下限として受け入れる
    def test_zero_size_is_ok(self):
        self.assertTrue(neo_chat_image_attach_check(0, 1)["ok"])

    # 型エラー: 大きさが float なら TypeError
    def test_float_size_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_attach_check(1.0, 10)

    # 型エラー: bool は int として扱わず TypeError
    def test_bool_size_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_attach_check(True, 10)

    # 型エラー: 上限が bool なら TypeError
    def test_bool_limit_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_attach_check(1, False)

    # 値エラー: 大きさが負なら ValueError
    def test_negative_size_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_attach_check(-1, 10)

    # 値エラー: 上限が 0 なら ValueError
    def test_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_attach_check(1, 0)


if __name__ == "__main__":
    unittest.main()
