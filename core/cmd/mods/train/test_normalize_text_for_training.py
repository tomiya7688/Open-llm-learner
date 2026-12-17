import unittest

from normalize_text_for_training import normalize_text_for_training


class NormalizeTextForTrainingTest(unittest.TestCase):
    # 正常な例: NFKC の変換、空白の整理、字下げの保持、改行の統一を確かめる
    def test_normal_cases(self):
        result = normalize_text_for_training("ＡＢＣ　１２３")
        self.assertIsInstance(result, dict)
        self.assertEqual(result["text"], "ABC 123")

        result = normalize_text_for_training("a  b\t\tc   \r\nd\re")
        self.assertEqual(result["text"], "a b c\nd\ne")

        result = normalize_text_for_training("  def f():  ")
        self.assertEqual(result["text"], "  def f():")

    # 壊れた例: 文字列以外は TypeError、連続する空行は 1 行にまとめる
    def test_broken_cases(self):
        with self.assertRaises(TypeError):
            normalize_text_for_training(b"abc")
        with self.assertRaises(TypeError):
            normalize_text_for_training(None)
        result = normalize_text_for_training("x\n\n\n\n\ny")
        self.assertEqual(result["text"], "x\n\ny")

    # 空の入力: 空文字・空白と改行だけは空文字になる
    def test_empty_input(self):
        self.assertEqual(normalize_text_for_training("")["text"], "")
        self.assertEqual(normalize_text_for_training("   \n  \n")["text"], "")


if __name__ == "__main__":
    unittest.main()
