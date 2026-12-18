import unittest

from neo_model_card_line_count import neo_model_card_line_count


class NeoModelCardLineCountTest(unittest.TestCase):
    # 正常系: 0 件を含む件数を表示する

    def test_shows_count(self):
        self.assertEqual(neo_model_card_line_count(5), "記載項目 5 件")

    def test_accepts_zero(self):
        self.assertEqual(neo_model_card_line_count(0), "記載項目 0 件")

    # 拒否系: 負の値と型違い（bool を含む）を確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_model_card_line_count(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_model_card_line_count(True)
        with self.assertRaises(TypeError):
            neo_model_card_line_count(2.0)
        with self.assertRaises(TypeError):
            neo_model_card_line_count("3")


if __name__ == "__main__":
    unittest.main()
