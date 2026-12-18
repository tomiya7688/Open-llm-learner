import unittest

from neo_truncate_label_text import truncate_label_text


class TestTruncateLabelText(unittest.TestCase):
    # 正常系: 上限以下はそのまま、超えたら先頭に「…」を付ける

    def test_上限以下はそのまま返す(self):
        self.assertEqual(truncate_label_text("abc", 5), "abc")

    def test_上限ちょうどはそのまま返す(self):
        self.assertEqual(truncate_label_text("abcde", 5), "abcde")

    def test_超えたら先頭の上限文字にを付ける(self):
        self.assertEqual(truncate_label_text("abcdefgh", 5), "abcde…")

    def test_上限1で先頭1文字と(self):
        self.assertEqual(truncate_label_text("abc", 1), "a…")

    def test_空文字はそのまま返す(self):
        self.assertEqual(truncate_label_text("", 3), "")

    def test_日本語も文字数で切る(self):
        self.assertEqual(truncate_label_text("あいうえお", 2), "あい…")

    def test_上限1で1文字はそのまま(self):
        self.assertEqual(truncate_label_text("a", 1), "a")

    def test_超過時の長さは上限プラス1(self):
        self.assertEqual(len(truncate_label_text("x" * 50, 10)), 11)

    # 異常系: 型違い・範囲外

    def test_textが数値は_TypeError(self):
        with self.assertRaises(TypeError):
            truncate_label_text(123, 3)

    def test_textが_None_は_TypeError(self):
        with self.assertRaises(TypeError):
            truncate_label_text(None, 3)

    def test_limitが_bool_は_TypeError(self):
        with self.assertRaises(TypeError):
            truncate_label_text("abc", True)

    def test_limitが_float_は_TypeError(self):
        with self.assertRaises(TypeError):
            truncate_label_text("abc", 2.0)

    def test_limitが文字列は_TypeError(self):
        with self.assertRaises(TypeError):
            truncate_label_text("abc", "2")

    def test_limit0は_ValueError(self):
        with self.assertRaises(ValueError):
            truncate_label_text("abc", 0)

    def test_limit負は_ValueError(self):
        with self.assertRaises(ValueError):
            truncate_label_text("abc", -1)

    def test_limitが負で空文字でも_ValueError(self):
        with self.assertRaises(ValueError):
            truncate_label_text("", -3)


if __name__ == "__main__":
    unittest.main()
