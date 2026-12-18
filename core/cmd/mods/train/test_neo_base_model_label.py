import unittest

from neo_base_model_label import neo_base_model_label


class NeoBaseModelLabelTest(unittest.TestCase):
    # 正常系: 前後の空白を除いたラベルになることを確認する

    def test_label_strips_surrounding_spaces(self):
        self.assertEqual(neo_base_model_label("  llama-7b  "), "ベースモデル: llama-7b")

    def test_label_keeps_inner_text(self):
        self.assertEqual(neo_base_model_label("my model"), "ベースモデル: my model")

    # 異常系: 空の名前と型違いの拒否を確認する

    def test_rejects_empty_or_blank_name(self):
        with self.assertRaises(ValueError):
            neo_base_model_label("")
        with self.assertRaises(ValueError):
            neo_base_model_label("   ")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_base_model_label(None)
        with self.assertRaises(TypeError):
            neo_base_model_label(7)


if __name__ == "__main__":
    unittest.main()
