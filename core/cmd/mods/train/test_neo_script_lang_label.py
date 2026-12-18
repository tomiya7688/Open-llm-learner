import unittest

from neo_script_lang_label import neo_script_lang_label


class NeoScriptLangLabelTest(unittest.TestCase):
    # 正常系: 三つの言語を表示名にする

    def test_maps_languages_to_labels(self):
        self.assertEqual(neo_script_lang_label("python"), "Python")
        self.assertEqual(neo_script_lang_label("shell"), "シェル")
        self.assertEqual(neo_script_lang_label("js"), "JavaScript")

    # 拒否系: 範囲外は ValueError、型違いは TypeError になる

    def test_rejects_unknown_language(self):
        with self.assertRaises(ValueError):
            neo_script_lang_label("ruby")
        with self.assertRaises(ValueError):
            neo_script_lang_label("Python")

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_script_lang_label(3)


if __name__ == "__main__":
    unittest.main()
