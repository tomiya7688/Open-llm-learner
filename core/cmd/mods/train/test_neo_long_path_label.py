import unittest

from neo_long_path_label import neo_long_path_label


class NeoLongPathLabelTest(unittest.TestCase):
    # 正常系: 40 文字以下はそのまま、超えたら先頭 10 字と末尾 25 字にする

    def test_keeps_path_of_40_chars_or_less(self):
        path = "a" * 40
        self.assertEqual(neo_long_path_label(path), path)

    def test_shortens_path_longer_than_40_chars(self):
        path = "0123456789" + "x" * 20 + "abcdefghijklmnopqrstuvwxy"
        self.assertEqual(len(path), 55)
        self.assertEqual(neo_long_path_label(path), "0123456789" + "…" + "abcdefghijklmnopqrstuvwxy")

    # 拒否系: 空と型違いを確認する

    def test_rejects_empty_or_blank(self):
        with self.assertRaises(ValueError):
            neo_long_path_label("")
        with self.assertRaises(ValueError):
            neo_long_path_label("   ")

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_long_path_label(True)
        with self.assertRaises(TypeError):
            neo_long_path_label(None)
