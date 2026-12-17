import unittest

from neo_label_text import make_label_text


class MakeLabelTextTest(unittest.TestCase):
    # 正常系: 「ラベル: 値」の一行になることを確認する

    def test_joins_label_and_value(self):
        self.assertEqual(make_label_text("loss", "0.25"), "loss: 0.25")

    def test_trims_label_whitespace(self):
        self.assertEqual(make_label_text("  seed ", "42"), "seed: 42")

    # 境界値: 空のラベルは値だけを返す

    def test_empty_label_returns_value_only(self):
        self.assertEqual(make_label_text("", "値のみ"), "値のみ")
        self.assertEqual(make_label_text("   ", "x"), "x")

    def test_empty_value_keeps_separator(self):
        self.assertEqual(make_label_text("name", ""), "name: ")

    def test_value_is_not_modified(self):
        self.assertEqual(make_label_text("path", " a b "), "path:  a b ")

    # 型エラー: str 以外を拒否する

    def test_rejects_non_string_label(self):
        for label in (None, 1, b"x"):
            with self.assertRaises(TypeError):
                make_label_text(label, "v")

    def test_rejects_non_string_value(self):
        for value in (None, 1.5, True):
            with self.assertRaises(TypeError):
                make_label_text("k", value)


if __name__ == "__main__":
    unittest.main()
