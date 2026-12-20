# pick_annotation_positions の試験。標準ライブラリの unittest だけを使う。
# 実行: cd core/cmd/mods/train && python3 -m unittest test_annotation_position -q
import unittest

from annotation_position import pick_annotation_positions


# {"責務":{"TestPickAnnotationPositions":"補足説明の挿入位置を決める関数の動作を確かめる"},
#  "処理":["複数語・見つからない語・同じ位置のまとめ・空の terms・エラー系を確かめる"],
#  "フィールド":{},
#  "補足":["各テストは独立して実行できる"]}
class TestPickAnnotationPositions(unittest.TestCase):

    # {"責務":{"test_multiple_terms":"複数の語がそれぞれの終わりの直後の位置で返ることを確かめる"},
    #  "処理":["2 語を含む本文に対して結果を比べる"],
    #  "引数":{},
    #  "戻り値":"なし（失敗時は unittest が報告する）"}
    def test_multiple_terms(self):
        # 語 abc は 0〜3、語 def は 6〜9 の位置にある
        result = pick_annotation_positions("abcXYZdef", ["abc", "def"])
        self.assertEqual(
            result,
            [
                {"term": "abc", "position": 3},
                {"term": "def", "position": 9},
            ],
        )

    # {"責務":{"test_missing_term_is_skipped":"本文に無い語が結果に含まれないことを確かめる"},
    #  "処理":["存在しない語と存在する語を混ぜて渡す"],
    #  "引数":{},
    #  "戻り値":"なし"}
    def test_missing_term_is_skipped(self):
        result = pick_annotation_positions("abcXYZ", ["zzz", "abc"])
        self.assertEqual(result, [{"term": "abc", "position": 3}])

    # {"責務":{"test_first_occurrence_is_used":"同じ語が複数回あっても最初の出現位置を使うことを確かめる"},
    #  "処理":["同じ語が 2 回現れる本文を渡す"],
    #  "引数":{},
    #  "戻り値":"なし"}
    def test_first_occurrence_is_used(self):
        result = pick_annotation_positions("ab ab", ["ab"])
        self.assertEqual(result, [{"term": "ab", "position": 2}])

    # {"責務":{"test_case_sensitive_match":"大文字小文字を区別して検索することを確かめる"},
    #  "処理":["大文字小文字だけが違う語を渡す"],
    #  "引数":{},
    #  "戻り値":"なし"}
    def test_case_sensitive_match(self):
        self.assertEqual(pick_annotation_positions("Ab", ["ab"]), [])
        self.assertEqual(pick_annotation_positions("Ab", ["AB"]), [])

    # {"責務":{"test_same_position_is_merged":"同じ挿入位置の語が 1 件にまとまることを確かめる"},
    #  "処理":["ab と xab は同じ位置 3 で終わる","指定順を入れ替えても、より前から始まる xab が残ることを確かめる"],
    #  "引数":{},
    #  "戻り値":"なし"}
    def test_same_position_is_merged(self):
        expected = [{"term": "xab", "position": 3}]
        self.assertEqual(pick_annotation_positions("xab", ["ab", "xab"]), expected)
        self.assertEqual(pick_annotation_positions("xab", ["xab", "ab"]), expected)

    # {"責務":{"test_empty_terms_returns_empty_list":"語が無いときに空の list を返すことを確かめる"},
    #  "処理":["空の terms を渡す","本文が空で語がある場合も確かめる"],
    #  "引数":{},
    #  "戻り値":"なし"}
    def test_empty_terms_returns_empty_list(self):
        self.assertEqual(pick_annotation_positions("abc", []), [])
        self.assertEqual(pick_annotation_positions("", ["abc"]), [])

    # {"責務":{"test_sorted_by_position":"結果が挿入位置の昇順になることを確かめる"},
    #  "処理":["語の指定順と本文中の出現順を逆にして渡す"],
    #  "引数":{},
    #  "戻り値":"なし"}
    def test_sorted_by_position(self):
        result = pick_annotation_positions("abcXYZdef", ["def", "abc"])
        positions = [item["position"] for item in result]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(positions, [3, 9])

    # {"責務":{"test_japanese_text":"日本語の本文でも位置が文字単位で返ることを確かめる"},
    #  "処理":["日本語の語を含む本文を渡す"],
    #  "引数":{},
    #  "戻り値":"なし"}
    def test_japanese_text(self):
        result = pick_annotation_positions("猫は動物です。", ["動物"])
        self.assertEqual(result, [{"term": "動物", "position": 4}])

    # {"責務":{"test_text_not_str_raises":"text が str でないとき ValueError になることを確かめる"},
    #  "処理":["数値・None・bytes を text に渡す"],
    #  "引数":{},
    #  "戻り値":"なし"}
    def test_text_not_str_raises(self):
        for bad in (123, None, b"abc"):
            with self.subTest(text=bad):
                with self.assertRaises(ValueError):
                    pick_annotation_positions(bad, ["abc"])

    # {"責務":{"test_terms_not_list_raises":"terms が list でないとき ValueError になることを確かめる"},
    #  "処理":["tuple・文字列・None を terms に渡す"],
    #  "引数":{},
    #  "戻り値":"なし"}
    def test_terms_not_list_raises(self):
        for bad in (("abc",), "abc", None):
            with self.subTest(terms=bad):
                with self.assertRaises(ValueError):
                    pick_annotation_positions("abc", bad)

    # {"責務":{"test_non_str_element_raises":"terms の要素が str でないとき ValueError になることを確かめる"},
    #  "処理":["数値・None を含む terms を渡す"],
    #  "引数":{},
    #  "戻り値":"なし"}
    def test_non_str_element_raises(self):
        with self.assertRaises(ValueError):
            pick_annotation_positions("abc", ["abc", 1])
        with self.assertRaises(ValueError):
            pick_annotation_positions("abc", [None])

    # {"責務":{"test_empty_string_element_raises":"terms に空文字列があるとき ValueError になることを確かめる"},
    #  "処理":["空文字列だけの terms と、他の語に混じった空文字列を渡す"],
    #  "引数":{},
    #  "戻り値":"なし"}
    def test_empty_string_element_raises(self):
        with self.assertRaises(ValueError):
            pick_annotation_positions("abc", [""])
        with self.assertRaises(ValueError):
            pick_annotation_positions("abc", ["abc", ""])


if __name__ == "__main__":
    unittest.main()
