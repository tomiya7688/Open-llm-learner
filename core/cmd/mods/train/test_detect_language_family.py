import unittest

from detect_language_family import SCRIPT_KEYS, detect_language_family


class DetectLanguageFamilyTest(unittest.TestCase):
    # 正常な例: 判定名・表示文言・割合の辞書の型を確かめる
    def test_normal_cases(self):
        result = detect_language_family("日本語の文章です")
        self.assertIsInstance(result, dict)
        self.assertEqual(result["family"], "ja")
        self.assertEqual(result["label"], "日本語")
        self.assertEqual(set(result["ratios"]), set(SCRIPT_KEYS))
        self.assertAlmostEqual(sum(result["ratios"].values()), 1.0)

        result = detect_language_family("This is a pen.")
        self.assertEqual(result["family"], "en")
        self.assertEqual(result["label"], "英語")

        result = detect_language_family("私はLinuxを使います")
        self.assertEqual(result["family"], "mixed")
        self.assertEqual(result["label"], "混在")

        result = detect_language_family('{"a": [1, 2]}')
        self.assertEqual(result["family"], "code")
        self.assertEqual(result["label"], "コード")

    # 壊れた例: 文字列以外は TypeError、数字だけなどは other になる
    def test_broken_cases(self):
        with self.assertRaises(TypeError):
            detect_language_family(123)
        with self.assertRaises(TypeError):
            detect_language_family(None)
        result = detect_language_family("12345")
        self.assertEqual(result["family"], "other")
        self.assertEqual(result["label"], "その他")

    # 空の入力: 空文字・空白だけは other で、割合は全て 0.0
    def test_empty_input(self):
        for text in ("", "   \n\t"):
            result = detect_language_family(text)
            self.assertEqual(result["family"], "other")
            self.assertEqual(result["ratios"], {key: 0.0 for key in SCRIPT_KEYS})


if __name__ == "__main__":
    unittest.main()
