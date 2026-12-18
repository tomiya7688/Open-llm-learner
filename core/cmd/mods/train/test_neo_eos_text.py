import unittest

from neo_eos_text import eos_text


class EosTextTest(unittest.TestCase):
    # 正常系: 終了記号が表示の一行になることを確認する

    def test_formats_eos_line(self):
        self.assertEqual(eos_text("</s>"), "終了記号: </s>")

    def test_keeps_single_character_eos(self):
        self.assertEqual(eos_text("."), "終了記号: .")

    # 境界系と拒否系: 空文字と型違いを確認する

    def test_rejects_empty_string(self):
        with self.assertRaises(ValueError):
            eos_text("")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            eos_text(None)
        with self.assertRaises(TypeError):
            eos_text(1)
        with self.assertRaises(TypeError):
            eos_text(False)


if __name__ == "__main__":
    unittest.main()
