import unittest

from neo_eval_every_text_u8723 import neo_eval_every_text_u8723


class NeoEvalEveryTextU8723Test(unittest.TestCase):
    # 正常系: 間隔を日本語の一行にする

    def test_formats_interval(self):
        self.assertEqual(neo_eval_every_text_u8723(100), "100 ステップごとに評価")
        self.assertEqual(neo_eval_every_text_u8723(1), "1 ステップごとに評価")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_below_one(self):
        with self.assertRaises(ValueError):
            neo_eval_every_text_u8723(0)
        with self.assertRaises(ValueError):
            neo_eval_every_text_u8723(-5)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_eval_every_text_u8723(True)
        with self.assertRaises(TypeError):
            neo_eval_every_text_u8723(10.0)


if __name__ == "__main__":
    unittest.main()
