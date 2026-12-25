"""Issue #168 のルールモデル (issue168_rules) の試験。

実行: cd core/cmd/mods/train && python3 -m unittest test_issue168_rules -q
"""

import unittest

from issue168_rules import apply_rules, local_context_counts, most_likely_next, window_match


# {"責務":"apply_rules の試験をまとめる","処理":["置換・順序・不正入力の各ケースを検証する"],"引数":{},"戻り値":"なし","エラー":"検証に失敗すると AssertionError"}
class ApplyRulesTest(unittest.TestCase):
    # {"責務":"単一規則で一致トークンだけ置換されることを確かめる","処理":["規則を1件適用する","置換結果を期待値と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_single_rule_replaces_matching_tokens(self):
        self.assertEqual(apply_rules(["a", "b", "a"], [("a", "x")]), ["x", "b", "x"])

    # {"責務":"規則が先頭から順に適用されることを確かめる","処理":["連鎖する2規則を適用する","後の規則が前の結果に効くことを見る"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_rules_apply_left_to_right(self):
        self.assertEqual(apply_rules(["a"], [("a", "b"), ("b", "c")]), ["c"])

    # {"責務":"逆順の規則では連鎖しないことを確かめる","処理":["同じ2規則を逆順で適用する","途中結果が残らないことを見る"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_reversed_rules_do_not_chain(self):
        self.assertEqual(apply_rules(["a"], [("b", "c"), ("a", "b")]), ["b"])

    # {"責務":"規則がない時に入力がそのまま返ることを確かめる","処理":["空の規則で適用する","結果が入力と同じか見る"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_empty_rules_return_copy(self):
        tokens = ["x", "y"]
        result = apply_rules(tokens, [])
        self.assertEqual(result, ["x", "y"])
        self.assertIsNot(result, tokens)

    # {"責務":"入力のトークン列が破壊されないことを確かめる","処理":["適用前後で入力を比べる"],"引数":{},"戻り値":"なし","エラー":"変化していれば AssertionError"}
    def test_input_tokens_not_mutated(self):
        tokens = ["a", "b"]
        apply_rules(tokens, [("a", "z")])
        self.assertEqual(tokens, ["a", "b"])

    # {"責務":"タプルの規則も受け付けることを確かめる","処理":["規則をタプルで渡す"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_tuple_rules_are_accepted(self):
        self.assertEqual(apply_rules(("a",), (("a", "q"),)), ["q"])

    # {"責務":"規則の要素数が2でなければ拒否されることを確かめる","処理":["3要素の規則を渡す"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_rule_with_wrong_length_raises(self):
        with self.assertRaises(ValueError):
            apply_rules(["a"], [("a", "b", "c")])

    # {"責務":"規則の要素が str でなければ拒否されることを確かめる","処理":["整数を含む規則を渡す"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_rule_with_non_str_raises(self):
        with self.assertRaises(ValueError):
            apply_rules(["a"], [("a", 1)])

    # {"責務":"tokens が str 以外を含む時に拒否されることを確かめる","処理":["整数を含むトークン列を渡す"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_tokens_with_non_str_raises(self):
        with self.assertRaises(ValueError):
            apply_rules(["a", 2], [("a", "b")])

    # {"責務":"rules が list でも tuple でもない時に拒否されることを確かめる","処理":["文字列を規則として渡す"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_rules_not_sequence_raises(self):
        with self.assertRaises(ValueError):
            apply_rules(["a"], "ab")


# {"責務":"window_match の試験をまとめる","処理":["一致位置・境界・不正入力の各ケースを検証する"],"引数":{},"戻り値":"なし","エラー":"検証に失敗すると AssertionError"}
class WindowMatchTest(unittest.TestCase):
    # {"責務":"複数の一致位置が昇順で返ることを確かめる","処理":["幅2のパターンを探す","位置の列を期待値と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_multiple_matches_in_order(self):
        self.assertEqual(window_match(["a", "b", "a", "b"], ["a", "b"], 2), [0, 2])

    # {"責務":"一致がない時に空リストを返すことを確かめる","処理":["存在しないパターンを探す"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_no_match_returns_empty(self):
        self.assertEqual(window_match(["a", "b"], ["c", "d"], 2), [])

    # {"責務":"窓が末尾にちょうど収まる位置を拾うことを確かめる","処理":["末尾一致のパターンを探す"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_match_at_end_boundary(self):
        self.assertEqual(window_match(["x", "a", "b"], ["a", "b"], 2), [1])

    # {"責務":"トークン数が幅より少ない時に空リストを返すことを確かめる","処理":["幅より短い列で探す"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_tokens_shorter_than_width(self):
        self.assertEqual(window_match(["a"], ["a", "b"], 2), [])

    # {"責務":"幅1で単語の位置を全て返すことを確かめる","処理":["幅1で探す"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_width_one_finds_all_positions(self):
        self.assertEqual(window_match(["a", "b", "a"], ["a"], 1), [0, 2])

    # {"責務":"width が bool の時に拒否されることを確かめる","処理":["True を幅として渡す"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_bool_width_rejected(self):
        with self.assertRaises(ValueError):
            window_match(["a"], ["a"], True)

    # {"責務":"width が 0 の時に拒否されることを確かめる","処理":["0 を幅として渡す"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_zero_width_rejected(self):
        with self.assertRaises(ValueError):
            window_match(["a"], [], 0)

    # {"責務":"パターンの長さと width が違う時に拒否されることを確かめる","処理":["長さ1のパターンに幅2を指定する"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_pattern_length_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            window_match(["a", "b"], ["a"], 2)


# {"責務":"local_context_counts の試験をまとめる","処理":["近傍数え上げ・半径・不正入力の各ケースを検証する"],"引数":{},"戻り値":"なし","エラー":"検証に失敗すると AssertionError"}
class LocalContextCountsTest(unittest.TestCase):
    # {"責務":"半径1で左右の近傍が数えられることを確かめる","処理":["3語の列で半径1の集計を作る","中央語の近傍を見る"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_radius_one_counts_both_sides(self):
        counts = local_context_counts(["a", "b", "c"], 1)
        self.assertEqual(counts["b"], {"a": 1, "c": 1})

    # {"責務":"半径2で距離2の近傍も数えられることを確かめる","処理":["半径2で集計する","先頭語の近傍を見る"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_radius_two_includes_distance_two(self):
        counts = local_context_counts(["a", "b", "c"], 2)
        self.assertEqual(counts["a"], {"b": 1, "c": 1})

    # {"責務":"語自身は近傍に含まれないことを確かめる","処理":["同じ語が並ぶ列で集計する","自己カウントがないか見る"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_self_is_not_counted(self):
        counts = local_context_counts(["a", "b"], 1)
        self.assertEqual(counts["a"], {"b": 1})
        self.assertNotIn("a", counts["a"])

    # {"責務":"近傍がない単独トークンが空の辞書で登録されることを確かめる","処理":["1語だけの列で集計する"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_single_token_has_empty_bucket(self):
        self.assertEqual(local_context_counts(["solo"], 1), {"solo": {}})

    # {"責務":"radius が 0 の時に拒否されることを確かめる","処理":["半径0で呼ぶ"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_zero_radius_raises(self):
        with self.assertRaises(ValueError):
            local_context_counts(["a"], 0)

    # {"責務":"radius が bool の時に拒否されることを確かめる","処理":["True を半径として渡す"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_bool_radius_raises(self):
        with self.assertRaises(ValueError):
            local_context_counts(["a"], True)


# {"責務":"most_likely_next の試験をまとめる","処理":["最頻出・同数・不在・空の各ケースを検証する"],"引数":{},"戻り値":"なし","エラー":"検証に失敗すると AssertionError"}
class MostLikelyNextTest(unittest.TestCase):
    # {"責務":"最も多い近傍が選ばれることを確かめる","処理":["出現数に差がある集計を作る","次語を取り出す"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_picks_highest_count(self):
        counts = {"a": {"b": 1, "c": 3}}
        self.assertEqual(most_likely_next(counts, "a"), "c")

    # {"責務":"同数の時は語の辞書順で先頭が選ばれることを確かめる","処理":["同数の近傍を用意する","次語を取り出す"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_tie_broken_lexicographically(self):
        counts = {"a": {"z": 2, "m": 2, "b": 1}}
        self.assertEqual(most_likely_next(counts, "a"), "m")

    # {"責務":"辞書にないトークンで None が返ることを確かめる","処理":["未登録のトークンで問い合わせる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_absent_token_returns_none(self):
        self.assertIsNone(most_likely_next({"a": {"b": 1}}, "x"))

    # {"責務":"近傍が空のトークンで None が返ることを確かめる","処理":["空の近傍を持つ集計で問い合わせる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_empty_neighbors_returns_none(self):
        self.assertIsNone(most_likely_next({"a": {}}, "a"))

    # {"責務":"counts が dict でない時に拒否されることを確かめる","処理":["リストを counts として渡す"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_counts_not_dict_raises(self):
        with self.assertRaises(ValueError):
            most_likely_next([], "a")

    # {"責務":"token が str でない時に拒否されることを確かめる","処理":["整数を token として渡す"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_token_not_str_raises(self):
        with self.assertRaises(ValueError):
            most_likely_next({"a": {"b": 1}}, 1)


# {"責務":"複数の関数を組み合わせた流れを確かめる","処理":["規則適用後の列で集計と次語予測を行う"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
class PipelineTest(unittest.TestCase):
    # {"責務":"規則で正規化した後に次語が予測できることを確かめる","処理":["大文字の語を規則で小文字化する","集計して次語を取り出す"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_rules_then_next_prediction(self):
        tokens = apply_rules(["A", "cat", "a", "cat", "a", "dog"], [("A", "a")])
        counts = local_context_counts(tokens, 1)
        self.assertEqual(most_likely_next(counts, "a"), "cat")


if __name__ == "__main__":
    unittest.main()
