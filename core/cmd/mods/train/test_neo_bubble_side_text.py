import unittest

from neo_bubble_side_text import bubble_side_text


class TestBubbleSideText(unittest.TestCase):
    # 正常系: 役割ごとの表示位置
    def test_user_right(self):
        self.assertEqual(bubble_side_text("user"), "右")

    def test_assistant_left(self):
        self.assertEqual(bubble_side_text("assistant"), "左")

    def test_system_center(self):
        self.assertEqual(bubble_side_text("system"), "中央")

    def test_result_is_str(self):
        self.assertIsInstance(bubble_side_text("user"), str)

    def test_three_roles_distinct(self):
        sides = {bubble_side_text(r) for r in ["user", "assistant", "system"]}
        self.assertEqual(len(sides), 3)

    def test_repeat_call_same_result(self):
        self.assertEqual(bubble_side_text("assistant"), bubble_side_text("assistant"))

    def test_result_is_one_word(self):
        self.assertNotIn(" ", bubble_side_text("system"))

    def test_user_not_left(self):
        self.assertNotEqual(bubble_side_text("user"), "左")

    # 異常系: 型違い・未知の役割
    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            bubble_side_text(None)

    def test_int_is_type_error(self):
        with self.assertRaises(TypeError):
            bubble_side_text(0)

    def test_list_is_type_error(self):
        with self.assertRaises(TypeError):
            bubble_side_text(["user"])

    def test_unknown_role_is_value_error(self):
        with self.assertRaises(ValueError):
            bubble_side_text("tool")

    def test_uppercase_is_value_error(self):
        with self.assertRaises(ValueError):
            bubble_side_text("User")

    def test_empty_is_value_error(self):
        with self.assertRaises(ValueError):
            bubble_side_text("")

    def test_space_is_value_error(self):
        with self.assertRaises(ValueError):
            bubble_side_text("user ")

    def test_japanese_is_value_error(self):
        with self.assertRaises(ValueError):
            bubble_side_text("ユーザー")


if __name__ == "__main__":
    unittest.main()
