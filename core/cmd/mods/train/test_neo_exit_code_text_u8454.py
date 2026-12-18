import unittest

from neo_exit_code_text_u8454 import neo_exit_code_text_u8454


class NeoExitCodeTextTest(unittest.TestCase):
    # 正常系: 0 の成功と、0 以外の失敗表示を確認する

    def test_zero_is_success(self):
        self.assertEqual(neo_exit_code_text_u8454(0), "成功")

    def test_one_is_failure(self):
        self.assertEqual(neo_exit_code_text_u8454(1), "失敗（終了コード 1）")

    def test_two_is_failure(self):
        self.assertEqual(neo_exit_code_text_u8454(2), "失敗（終了コード 2）")

    def test_127_is_failure(self):
        self.assertEqual(neo_exit_code_text_u8454(127), "失敗（終了コード 127）")

    def test_255_is_failure(self):
        self.assertEqual(neo_exit_code_text_u8454(255), "失敗（終了コード 255）")

    def test_negative_code_is_shown_as_is(self):
        self.assertEqual(neo_exit_code_text_u8454(-1), "失敗（終了コード -1）")

    def test_130_is_failure(self):
        self.assertEqual(neo_exit_code_text_u8454(130), "失敗（終了コード 130）")

    def test_42_is_failure(self):
        self.assertEqual(neo_exit_code_text_u8454(42), "失敗（終了コード 42）")

    # 異常系: 型違い（bool・float・NaN を含む）を確認する

    def test_rejects_float_zero(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text_u8454(0.0)

    def test_rejects_float_one(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text_u8454(1.0)

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text_u8454(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text_u8454(False)

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text_u8454(None)

    def test_rejects_str_zero(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text_u8454("0")

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text_u8454([0])

    def test_rejects_nan(self):
        with self.assertRaises(TypeError):
            neo_exit_code_text_u8454(float("nan"))


if __name__ == "__main__":
    unittest.main()
