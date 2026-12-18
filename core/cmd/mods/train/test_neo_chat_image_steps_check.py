# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_steps_check import neo_chat_image_steps_check


class NeoChatImageStepsCheckTest(unittest.TestCase):
    # 正常系: 手数 1 は ok
    def test_lower_bound_is_ok(self):
        self.assertEqual(neo_chat_image_steps_check(1), {"ok": True, "problems": []})

    # 境界: 手数 150 は上限と同じなので ok
    def test_upper_bound_is_ok(self):
        self.assertTrue(neo_chat_image_steps_check(150)["ok"])

    # 境界: 手数 0 は下限未満なので problems に入る
    def test_zero_reports_problem(self):
        result = neo_chat_image_steps_check(0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["手数が範囲外"])

    # 境界: 手数 151 は上限を超えるので problems に入る
    def test_over_upper_bound_reports_problem(self):
        result = neo_chat_image_steps_check(151)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["手数が範囲外"])

    # 型エラー: None は TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_steps_check(None)

    # 型エラー: float は TypeError
    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_steps_check(10.0)

    # 型エラー: bool は int として扱わず TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_steps_check(True)


if __name__ == "__main__":
    unittest.main()
