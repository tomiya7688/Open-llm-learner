import unittest

from neo_eval_every_text_u8514 import neo_eval_every_text_u8514


class NeoEvalEveryTextU8514Test(unittest.TestCase):
    # 正常系: 評価間隔の表示を確認する

    def test_minimum_interval(self):
        self.assertEqual(neo_eval_every_text_u8514(1), "1 ステップごとに評価")

    def test_typical_interval(self):
        self.assertEqual(neo_eval_every_text_u8514(100), "100 ステップごとに評価")

    def test_large_interval(self):
        self.assertEqual(neo_eval_every_text_u8514(10000), "10000 ステップごとに評価")

    def test_ten_interval(self):
        self.assertEqual(neo_eval_every_text_u8514(10), "10 ステップごとに評価")

    def test_returns_str(self):
        self.assertIsInstance(neo_eval_every_text_u8514(5), str)

    def test_same_input_same_output(self):
        self.assertEqual(neo_eval_every_text_u8514(50), neo_eval_every_text_u8514(50))

    def test_different_intervals_differ(self):
        self.assertNotEqual(neo_eval_every_text_u8514(2), neo_eval_every_text_u8514(3))

    def test_suffix_fixed(self):
        self.assertTrue(neo_eval_every_text_u8514(7).endswith("ステップごとに評価"))

    # 異常系: 範囲外と型違いを確認する

    def test_rejects_zero(self):
        with self.assertRaises(ValueError):
            neo_eval_every_text_u8514(0)

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_eval_every_text_u8514(-1)

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            neo_eval_every_text_u8514(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            neo_eval_every_text_u8514(False)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_eval_every_text_u8514(10.0)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            neo_eval_every_text_u8514("10")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_eval_every_text_u8514(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_eval_every_text_u8514([10])


if __name__ == "__main__":
    unittest.main()
