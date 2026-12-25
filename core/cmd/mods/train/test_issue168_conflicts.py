"""Issue #168 追補 (E201) の規則衝突・循環検出と距離重みの試験。

実行: cd core/cmd/mods/train && python3 -m unittest test_issue168_conflicts -q
"""

import unittest

from issue168_conflicts import find_conflicts, find_cycles, weighted_neighbors


# {"責務":"規則の衝突検出を試験する","処理":["衝突・循環・距離重みの各ケースを検証する"],"引数":{},"戻り値":"なし","エラー":"検証に失敗すると AssertionError"}
class Issue168ConflictsTest(unittest.TestCase):
    # {"責務":"同じパターンで置換語が違う組を衝突として検出することを確かめる","処理":["衝突のある規則を渡す","組の番号と理由の有無を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_conflict_same_pattern_different_output(self):
        result = find_conflicts([("a", "x"), ("a", "y")])
        self.assertEqual([(c["i"], c["j"]) for c in result], [(0, 1)])
        self.assertIn("a", result[0]["reason"])

    # {"責務":"置換語が同じなら衝突としないことを確かめる","処理":["同一の規則の組を渡す","結果が空であることを比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_no_conflict_same_output(self):
        self.assertEqual(find_conflicts([("a", "x"), ("a", "x")]), [])

    # {"責務":"パターンが違えば衝突としないことを確かめる","処理":["別パターンの規則を渡す","結果が空であることを比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_no_conflict_different_patterns(self):
        self.assertEqual(find_conflicts([("a", "x"), ("b", "y")]), [])

    # {"責務":"衝突の番号が全組を網羅することを確かめる","処理":["3規則中3組の衝突を作る","組の集合を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_conflicts_all_pairs_listed(self):
        rules = [("a", "x"), ("a", "y"), ("a", "z")]
        pairs = [(c["i"], c["j"]) for c in find_conflicts(rules)]
        self.assertEqual(pairs, [(0, 1), (0, 2), (1, 2)])

    # {"責務":"空の規則の並びで衝突が無いことを確かめる","処理":["空リストを渡す","結果が空であることを比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_conflicts_empty_rules(self):
        self.assertEqual(find_conflicts([]), [])

    # {"責務":"タプルの規則を受け付けることを確かめる","処理":["タプルの対を渡す","衝突の有無を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_conflicts_accepts_tuple_rules(self):
        self.assertEqual(len(find_conflicts((("a", "x"), ("a", "y")))), 1)

    # {"責務":"規則の型不正を拒否することを確かめる","処理":["rules が list でない値を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_conflicts_rejects_non_list_rules(self):
        with self.assertRaises(ValueError):
            find_conflicts("ab")

    # {"責務":"規則の長さ不正を拒否することを確かめる","処理":["3要素の規則を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_conflicts_rejects_wrong_rule_length(self):
        with self.assertRaises(ValueError):
            find_conflicts([("a", "x", "z")])

    # {"責務":"規則の要素の型不正を拒否することを確かめる","処理":["置換語が int の規則を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_conflicts_rejects_non_str_element(self):
        with self.assertRaises(ValueError):
            find_conflicts([("a", 1)])

    # {"責務":"単純な自己循環を検出することを確かめる","処理":["出力が自分のパターンに等しい規則を渡す","循環の一覧を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_cycle_self_loop(self):
        self.assertEqual(find_cycles([("a", "a")]), [[0]])

    # {"責務":"二規則の循環を検出し重複を作らないことを確かめる","処理":["a→b と b→a の循環を渡す","循環の一覧を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_cycle_two_rules_once(self):
        self.assertEqual(find_cycles([("a", "b"), ("b", "a")]), [[0, 1]])

    # {"責務":"連鎖はあるが循環がなければ空を返すことを確かめる","処理":["a→b→c の連鎖を渡す","循環が空であることを比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_cycle_none_for_chain(self):
        self.assertEqual(find_cycles([("a", "b"), ("b", "c")]), [])

    # {"責務":"三規則の循環を始点を最小番号にして返すことを確かめる","処理":["三角の循環を渡す","循環の一覧を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_cycle_three_rules_starts_at_min(self):
        rules = [("b", "c"), ("c", "a"), ("a", "b")]
        self.assertEqual(find_cycles(rules), [[0, 1, 2]])

    # {"責務":"二つの独立した循環を両方検出することを確かめる","処理":["循環が二つある規則を渡す","循環の一覧を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_cycle_two_independent(self):
        rules = [("a", "b"), ("b", "a"), ("c", "c")]
        self.assertEqual(find_cycles(rules), [[0, 1], [2]])

    # {"責務":"規則の形式不正を循環検出でも拒否することを確かめる","処理":["rules に None を入れた対を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_cycle_rejects_invalid_rules(self):
        with self.assertRaises(ValueError):
            find_cycles([None])

    # {"責務":"距離 0 の重みが 1 になることを確かめる","処理":["距離 0 の近傍を渡す","重みを比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_weight_distance_zero(self):
        self.assertEqual(weighted_neighbors([("a", 0)]), {"a": 1.0})

    # {"責務":"距離の逆数で重みが決まることを確かめる","処理":["距離 1 と 3 の近傍を渡す","重みを比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_weight_inverse_distance(self):
        result = weighted_neighbors([("a", 1), ("b", 3)])
        self.assertAlmostEqual(result["a"], 0.5)
        self.assertAlmostEqual(result["b"], 0.25)

    # {"責務":"同じ近傍の重みが合計されることを確かめる","処理":["同じキーを二回渡す","合計を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_weight_repeated_key_summed(self):
        result = weighted_neighbors([("a", 1), ("a", 1)])
        self.assertAlmostEqual(result["a"], 1.0)

    # {"責務":"空の入力で空の dict を返すことを確かめる","処理":["空リストを渡す","空の dict であることを比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_weight_empty_input(self):
        self.assertEqual(weighted_neighbors([]), {})

    # {"責務":"負の距離を拒否することを確かめる","処理":["距離 -1 を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_weight_rejects_negative(self):
        with self.assertRaises(ValueError):
            weighted_neighbors([("a", -1)])

    # {"責務":"bool の距離を拒否することを確かめる","処理":["距離 True を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_weight_rejects_bool_distance(self):
        with self.assertRaises(ValueError):
            weighted_neighbors([("a", True)])

    # {"責務":"小数の距離を拒否することを確かめる","処理":["距離 1.5 を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_weight_rejects_float_distance(self):
        with self.assertRaises(ValueError):
            weighted_neighbors([("a", 1.5)])

    # {"責務":"distances の型不正を拒否することを確かめる","処理":["文字列を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_weight_rejects_non_list(self):
        with self.assertRaises(ValueError):
            weighted_neighbors("ab")


if __name__ == "__main__":
    unittest.main()
