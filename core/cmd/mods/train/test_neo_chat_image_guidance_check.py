# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_guidance_check import neo_chat_image_guidance_check


class NeoChatImageGuidanceCheckTest(unittest.TestCase):
    # 正常系: 範囲内の強さは ok
    def test_in_range_is_ok(self):
        self.assertEqual(neo_chat_image_guidance_check(7.5), {"ok": True, "problems": []})

    # 境界: 下限 1.0 は ok
    def test_minimum_boundary_is_ok(self):
        self.assertTrue(neo_chat_image_guidance_check(1.0)["ok"])

    # 境界: 上限 20.0 は ok
    def test_maximum_boundary_is_ok(self):
        self.assertTrue(neo_chat_image_guidance_check(20.0)["ok"])

    # 範囲外: 下限未満は problems に入る
    def test_below_minimum_is_problem(self):
        self.assertEqual(
            neo_chat_image_guidance_check(0.9),
            {"ok": False, "problems": ["指示の強さが範囲外"]},
        )

    # 範囲外: 上限超は problems に入る
    def test_above_maximum_is_problem(self):
        self.assertFalse(neo_chat_image_guidance_check(20.1)["ok"])

    # 型エラー: int は TypeError（float のみ受け付ける）
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_guidance_check(5)

    # 型エラー: bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_guidance_check(True)


if __name__ == "__main__":
    unittest.main()
