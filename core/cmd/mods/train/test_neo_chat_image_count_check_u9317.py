# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_count_check_u9317 import neo_chat_image_count_check_u9317


class NeoChatImageCountCheckU9317Test(unittest.TestCase):
    # 正常系: 件数 0 は ok
    def test_zero_is_ok(self):
        self.assertEqual(neo_chat_image_count_check_u9317(0), {"ok": True, "problems": []})

    # 境界: 件数 16 は上限と同じなので ok
    def test_upper_bound_is_ok(self):
        self.assertTrue(neo_chat_image_count_check_u9317(16)["ok"])

    # 境界: 件数 17 は上限を超えるので problems に入る
    def test_over_upper_bound_reports_problem(self):
        result = neo_chat_image_count_check_u9317(17)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["画像が多すぎる"])

    # 値エラー: 負の件数は ValueError
    def test_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_count_check_u9317(-1)

    # 型エラー: float は TypeError
    def test_float_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_count_check_u9317(1.0)

    # 型エラー: bool は int として扱わず TypeError
    def test_bool_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_count_check_u9317(True)


if __name__ == "__main__":
    unittest.main()
