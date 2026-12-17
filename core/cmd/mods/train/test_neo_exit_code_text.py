import unittest

from neo_exit_code_text import neo_exit_code_text


class NeoExitCodeTextTest(unittest.TestCase):
    # 正常系: 固定の語と数字の表示を確認する

    def test_zero_is_normal_exit(self):
        self.assertEqual(neo_exit_code_text(0), "正常終了")

    def test_one_is_general_error(self):
        self.assertEqual(neo_exit_code_text(1), "一般エラー")

    def test_two_is_usage_error(self):
        self.assertEqual(neo_exit_code_text(2), "使い方の誤り")

    def test_three_shows_number(self):
        self.assertEqual(neo_exit_code_text(3), "終了コード 3")

    def test_large_code_shows_number(self):
        self.assertEqual(neo_exit_code_text(127), "終了コード 127")

    def test_max_byte_code_shows_number(self):
        self.assertEqual(neo_exit_code_text(255), "終了コード 255")

    def test_ten_shows_number(self):
        self.assertEqual(neo_exit_code_text(10), "終了コード 10")

    def test_code_one_hundred_shows_number(self):
        self.assertEqual(neo_exit_code_text(100), "終了コード 100")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative_code(self):
        with self.assertRaises(ValueError):
            neo_exit_code_text(-1)

    def test_rejects_large_negative_code(self):
        with self.assertRaises(ValueError):
            neo_exit_code_text(-100)

    def test_rejects_true(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text(True)

    def test_rejects_false(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text(False)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text(0.0)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text("1")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text([0])


if __name__ == "__main__":
    unittest.main()
