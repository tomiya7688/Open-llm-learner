"""check_glossary の単体試験。標準ライブラリの unittest のみを使う。"""

import unittest

from glossary_check import check_glossary


# GlossaryCheckTest
# {
#   "責務": "check_glossary の正常系・欠落検出・複数用語・空の対訳列・型エラーを検査する。",
#   "処理": "各テストが対訳と用語集を組み、戻り値または例外を確かめる。",
#   "副作用": "なし。",
#   "補足": "実行は cd core/cmd/mods/train && python3 -m unittest test_glossary_check -q。"
# }
class GlossaryCheckTest(unittest.TestCase):

    # 用語がすべて訳されていれば ok になることを確かめる。
    def test_all_terms_translated(self):
        pairs = [{"source": "猫が好きです", "target": "I like cats"}]
        result = check_glossary(pairs, {"猫": "cat"})
        self.assertEqual(result, {"ok": True, "missing": []})

    # 原語が source にあるのに訳語が target に無い組が検出されることを確かめる。
    def test_missing_translation_detected(self):
        pairs = [
            {"source": "猫が好きです", "target": "I like cats"},
            {"source": "猫が寝ています", "target": "The kitten sleeps"},
        ]
        result = check_glossary(pairs, {"猫": "cat"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["missing"], [{"index": 1, "term": "猫"}])

    # 原語が source に無い組は、訳語が無くても検出されないことを確かめる。
    def test_term_absent_from_source_is_ignored(self):
        pairs = [{"source": "犬が好きです", "target": "I like dogs"}]
        result = check_glossary(pairs, {"猫": "cat"})
        self.assertEqual(result, {"ok": True, "missing": []})

    # 複数の用語がそれぞれ独立に検査され、同じ組に複数の欠落が出ることを確かめる。
    def test_multiple_terms_checked_independently(self):
        pairs = [
            {"source": "猫と犬", "target": "cat and a dog"},
            {"source": "猫と犬", "target": "a cat and a hound"},
            {"source": "猫と犬", "target": "nothing"},
        ]
        glossary = {"猫": "cat", "犬": "dog"}
        result = check_glossary(pairs, glossary)
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["missing"],
            [
                {"index": 1, "term": "犬"},
                {"index": 2, "term": "猫"},
                {"index": 2, "term": "犬"},
            ],
        )

    # 空の対訳列は、用語集が何であっても ok になることを確かめる。
    def test_empty_pairs_is_ok(self):
        self.assertEqual(check_glossary([], {"猫": "cat"}), {"ok": True, "missing": []})
        self.assertEqual(check_glossary([], {}), {"ok": True, "missing": []})

    # 用語集が空なら、どの対訳も検査対象にならないことを確かめる。
    def test_empty_glossary_is_ok(self):
        pairs = [{"source": "猫", "target": "x"}]
        self.assertEqual(check_glossary(pairs, {}), {"ok": True, "missing": []})

    # 型や形の不正は ValueError になることを確かめる。
    def test_type_errors_raise_value_error(self):
        valid_pair = {"source": "猫", "target": "cat"}
        cases = [
            ("pairs が list でない", ({"source": "猫", "target": "cat"}, {"猫": "cat"})),
            ("glossary が dict でない", ([valid_pair], ["猫", "cat"])),
            ("pairs の要素が dict でない", (["猫"], {"猫": "cat"})),
            ("対訳のキーが不足", ([{"source": "猫"}], {"猫": "cat"})),
            ("対訳に余分なキー", ([{"source": "猫", "target": "cat", "x": 1}], {"猫": "cat"})),
            ("source が str でない", ([{"source": 1, "target": "cat"}], {"猫": "cat"})),
            ("glossary のキーが空", ([valid_pair], {"": "cat"})),
            ("glossary の値が str でない", ([valid_pair], {"猫": 1})),
            ("glossary の値が空", ([valid_pair], {"猫": ""})),
        ]
        for label, (pairs, glossary) in cases:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    check_glossary(pairs, glossary)


if __name__ == "__main__":
    unittest.main()
