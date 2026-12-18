import unittest

from neo_exit_hint_text import neo_exit_hint_text


class NeoExitHintTextTest(unittest.TestCase):
    # 正常系: 終了コードごとの案内を確認する

    def test_zero_is_normal_exit(self):
        self.assertEqual(neo_exit_hint_text(0), "正常終了")

    def test_two_is_usage_error(self):
        self.assertEqual(neo_exit_hint_text(2), "使い方の誤り")

    def test_one_is_abnormal_exit(self):
        self.assertEqual(neo_exit_hint_text(1), "異常終了 1")

    def test_three_is_abnormal_exit(self):
        self.assertEqual(neo_exit_hint_text(3), "異常終了 3")

    def test_large_code(self):
        self.assertEqual(neo_exit_hint_text(255), "異常終了 255")

    def test_negative_code_is_shown_as_is(self):
        self.assertEqual(neo_exit_hint_text(-1), "異常終了 -1")

    def test_one_is_not_usage_error(self):
        self.assertNotEqual(neo_exit_hint_text(1), neo_exit_hint_text(2))

    def test_zero_is_not_abnormal(self):
        self.assertFalse(neo_exit_hint_text(0).startswith("異常終了"))

    # 異常系: 型違いを確認する

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            neo_exit_hint_text(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            neo_exit_hint_text(False)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_exit_hint_text(0.0)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            neo_exit_hint_text("0")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_exit_hint_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_exit_hint_text([0])

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            neo_exit_hint_text(b"0")

    def test_rejects_dict(self):
        with self.assertRaises(TypeError):
            neo_exit_hint_text({"code": 0})


if __name__ == "__main__":
    unittest.main()
