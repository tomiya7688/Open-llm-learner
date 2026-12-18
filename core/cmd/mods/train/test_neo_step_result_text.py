import unittest

from neo_step_result_text import neo_step_result_text


class NeoStepResultTextTest(unittest.TestCase):
    # 正常系: 成否に応じた表示を確認する

    def test_success_text(self):
        self.assertEqual(neo_step_result_text(3, True), "3 手順、成功")
        self.assertEqual(neo_step_result_text(0, True), "0 手順、成功")

    def test_failure_text(self):
        self.assertEqual(neo_step_result_text(5, False), "5 手順、失敗")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_steps(self):
        with self.assertRaises(ValueError):
            neo_step_result_text(-1, True)

    def test_rejects_bool_steps_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_step_result_text(True, True)
        with self.assertRaises(TypeError):
            neo_step_result_text(2.0, True)

    def test_rejects_non_bool_ok(self):
        with self.assertRaises(TypeError):
            neo_step_result_text(2, 1)
        with self.assertRaises(TypeError):
            neo_step_result_text(2, "ok")


if __name__ == "__main__":
    unittest.main()
