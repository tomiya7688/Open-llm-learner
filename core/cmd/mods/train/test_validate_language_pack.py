import unittest

from validate_language_pack import validate_language_pack

VALID_PACK = {
    "name": "ja",
    "scripts": ["hiragana", "kanji"],
    "preprocess": {"nfkc": True},
    "vocab_policy": "char",
}


class ValidateLanguagePackTest(unittest.TestCase):
    # 正常な例: 必須項目が全て揃い、型も正しい時は ok になる
    def test_normal_case(self):
        result = validate_language_pack(VALID_PACK)
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"missing": [], "invalid": [], "ok": True})

    # 壊れた例: 欠落は missing、型が違うものは invalid に入る
    def test_broken_cases(self):
        result = validate_language_pack({"name": "ja"})
        self.assertEqual(result["missing"], ["scripts", "preprocess", "vocab_policy"])
        self.assertEqual(result["invalid"], [])
        self.assertFalse(result["ok"])

        broken = dict(VALID_PACK, scripts="ja", preprocess=[], name="")
        result = validate_language_pack(broken)
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["invalid"], ["name", "scripts", "preprocess"])
        self.assertFalse(result["ok"])

        with self.assertRaises(TypeError):
            validate_language_pack(["ja"])

    # 空の入力: 空の辞書は全ての必須項目が欠落になる
    def test_empty_input(self):
        result = validate_language_pack({})
        self.assertEqual(result["missing"], ["name", "scripts", "preprocess", "vocab_policy"])
        self.assertEqual(result["invalid"], [])
        self.assertFalse(result["ok"])


if __name__ == "__main__":
    unittest.main()
