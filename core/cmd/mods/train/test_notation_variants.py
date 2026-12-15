import unittest

import notation_variants


# 表記ゆれの検出（find_variants）の試験
class TestFindVariants(unittest.TestCase):
    # ゆれを大文字小文字を区別せず見つけ、正の表記を提案する
    def test_variant_is_found_case_insensitively(self):
        result = notation_variants.find_variants([("JavaScript", "Java script")], "Java script と JAVA SCRIPT")
        self.assertEqual(result, [
            {"pos": 0, "found": "Java script", "suggest": "JavaScript"},
            {"pos": 14, "found": "JAVA SCRIPT", "suggest": "JavaScript"},
        ])

    # ゆれがない本文は提案しない（正の表記だけの本文）
    def test_correct_spelling_only_gives_no_suggestion(self):
        result = notation_variants.find_variants([("JavaScript", "Java script")], "JavaScript は正しい")
        self.assertEqual(result, [])

    # 複数の組の提案は位置の順に並ぶ
    def test_suggestions_are_sorted_by_position(self):
        pairs = [("東京", "トウキョウ"), ("大阪", "オオサカ")]
        result = notation_variants.find_variants(pairs, "オオサカ、トウキョウ")
        self.assertEqual([item["pos"] for item in result], [0, 5])
        self.assertEqual([item["suggest"] for item in result], ["大阪", "東京"])

    # 重ならない出現を数える（aa は aaaa に二つ）
    def test_non_overlapping_matches(self):
        result = notation_variants.find_variants([("b", "aa")], "aaaa")
        self.assertEqual([item["pos"] for item in result], [0, 2])

    # 拒否: 組が二つ組でない・正とゆれが同じ（大文字小文字だけの違いを含む）・空の表記・本文が文字列でない
    def test_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            notation_variants.find_variants([("正", "ゆれ", "x")], "ゆれ")
        with self.assertRaises(ValueError):
            notation_variants.find_variants([("abc", "ABC")], "abc")
        with self.assertRaises(ValueError):
            notation_variants.find_variants([("abc", "abc")], "abc")
        with self.assertRaises(ValueError):
            notation_variants.find_variants([("", "x")], "x")
        with self.assertRaises(ValueError):
            notation_variants.find_variants([("正", "ゆれ")], None)

    # 境界: 空の本文・ゆれがない本文は空の提案になる
    def test_empty_or_no_match_gives_empty_list(self):
        self.assertEqual(notation_variants.find_variants([("正", "ゆれ")], ""), [])
        self.assertEqual(notation_variants.find_variants([("正", "ゆれ")], "別の文"), [])


if __name__ == "__main__":
    unittest.main()
