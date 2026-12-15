import unittest

import translation_glossary


# 対訳表の整合（check_glossary）の試験
class TestCheckGlossary(unittest.TestCase):
    # 訳語が同じ文にあれば不一致も missing もない
    def test_matching_translation_has_no_mismatch(self):
        result = translation_glossary.check_glossary([("猫", "cat")], "猫 is a cat.")
        self.assertEqual(result, {"mismatches": [], "missing": []})

    # 訳語が違う箇所は位置・原語・期待した訳語つきで返し、一度も一致しない原語は missing に入る
    def test_wrong_translation_is_reported(self):
        result = translation_glossary.check_glossary([("猫", "cat")], "猫 is a dog.")
        self.assertEqual(result["mismatches"], [{"pos": 0, "source": "猫", "expected": "cat"}])
        self.assertEqual(result["missing"], ["猫"])

    # 同じ原語が複数回出る時は、出現ごとに位置を返す
    def test_each_occurrence_is_checked(self):
        result = translation_glossary.check_glossary([("猫", "cat")], "猫 cat. 猫 dog.")
        self.assertEqual(result["mismatches"], [{"pos": 7, "source": "猫", "expected": "cat"}])
        self.assertEqual(result["missing"], [])

    # 本文に出ない原語は missing に入らない
    def test_absent_source_is_not_missing(self):
        result = translation_glossary.check_glossary([("犬", "dog"), ("猫", "cat")], "猫 is a cat.")
        self.assertEqual(result, {"mismatches": [], "missing": []})

    # 拒否: 二つ組でない・原語が空・本文が文字列でない・列でない
    def test_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            translation_glossary.check_glossary([("猫", "cat", "x")], "猫")
        with self.assertRaises(ValueError):
            translation_glossary.check_glossary([("", "cat")], "猫")
        with self.assertRaises(ValueError):
            translation_glossary.check_glossary([("猫", "cat")], 1)
        with self.assertRaises(ValueError):
            translation_glossary.check_glossary("猫", "猫")
        with self.assertRaises(ValueError):
            translation_glossary.check_glossary([(1, "cat")], "猫")

    # 境界: 空の本文と空の対訳表は空の結果になる
    def test_empty_inputs_give_empty_result(self):
        self.assertEqual(translation_glossary.check_glossary([("猫", "cat")], ""),
                         {"mismatches": [], "missing": []})
        self.assertEqual(translation_glossary.check_glossary([], "猫 is a cat."),
                         {"mismatches": [], "missing": []})


if __name__ == "__main__":
    unittest.main()
