# issue152_capability（Issue #152）の試験。重み付き平均、欠けた能力、最高の能力の同点、正の不足、統合の真偽を確かめる。
# {"責務":{"モジュール":"issue152_capability の四つの関数を、正常系と誤りの両方で確かめる"},
#  "処理":["combine_scores の加重平均・欠けた能力・誤りを確かめる","best_ability_head の最高・同点・空の誤りを確かめる","gap_report の正の不足だけを確かめる","integrate_ok の真偽を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import issue152_capability as cap  # noqa: E402


class CombineScoresTest(unittest.TestCase):
    # {"責務":{"test_weighted_mean_exact":"重み付き平均の値が式どおりになることを確かめる"},"処理":["重み 1:3 の二つの採点を合成し、期待値と比べる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_weighted_mean_exact(self):
        parts = [{"reason": 0.5}, {"reason": 1.0}]
        out = cap.combine_scores(parts, [1, 3])
        self.assertAlmostEqual(out["reason"], 0.875)

    # {"責務":{"test_equal_weights_is_plain_mean":"重みが等しいとき単純平均になることを確かめる"},"処理":["重み 1 と 1 で合成する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_equal_weights_is_plain_mean(self):
        parts = [{"code": 0.2}, {"code": 0.6}]
        out = cap.combine_scores(parts, [2, 2])
        self.assertAlmostEqual(out["code"], 0.4)

    # {"責務":{"test_missing_ability_counts_as_zero":"欠けた能力が 0 として平均に入ることを確かめる"},"処理":["片方の part にだけある能力を合成する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_missing_ability_counts_as_zero(self):
        parts = [{"math": 0.8}, {"code": 0.4}]
        out = cap.combine_scores(parts, [1, 1])
        self.assertAlmostEqual(out["math"], 0.4)
        self.assertAlmostEqual(out["code"], 0.2)

    # {"責務":{"test_union_of_abilities":"能力名が和集合で出ることを確かめる"},"処理":["重なりの無い二つの part を合成し、キーを比べる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_union_of_abilities(self):
        out = cap.combine_scores([{"a": 0.1}, {"b": 0.9}], [1, 1])
        self.assertEqual(sorted(out.keys()), ["a", "b"])

    # {"責務":{"test_does_not_mutate_input":"引数の dict を書き換えないことを確かめる"},"処理":["合成の前後で入力を比べる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_does_not_mutate_input(self):
        parts = [{"a": 0.5}]
        cap.combine_scores(parts, [1])
        self.assertEqual(parts, [{"a": 0.5}])

    # {"責務":{"test_empty_parts_error":"parts が空のとき ValueError になることを確かめる"},"処理":["空のリストで合成する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_empty_parts_error(self):
        with self.assertRaises(ValueError):
            cap.combine_scores([], [])

    # {"責務":{"test_weight_length_mismatch_error":"重みの長さが違うとき ValueError になることを確かめる"},"処理":["長さの違う重みで合成する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_weight_length_mismatch_error(self):
        with self.assertRaises(ValueError):
            cap.combine_scores([{"a": 0.1}, {"a": 0.2}], [1])

    # {"責務":{"test_bad_weight_error":"重みが 0 や負や無限大のとき ValueError になることを確かめる"},"処理":["不正な重みを順に合成へ渡す"],"引数":{},"戻り値":{},"副作用":{}}
    def test_bad_weight_error(self):
        for bad in (0, -1, float("inf"), True):
            with self.subTest(weight=bad):
                with self.assertRaises(ValueError):
                    cap.combine_scores([{"a": 0.1}], [bad])


class BestAbilityHeadTest(unittest.TestCase):
    # {"責務":{"test_highest_wins":"最高得点の能力が選ばれることを確かめる"},"処理":["三つの能力から最高を選ぶ"],"引数":{},"戻り値":{},"副作用":{}}
    def test_highest_wins(self):
        self.assertEqual(cap.best_ability_head({"a": 0.2, "b": 0.9, "c": 0.5}), "b")

    # {"責務":{"test_tie_broken_by_name_order":"同点は能力名の昇順で先のものが選ばれることを確かめる"},"処理":["同点の二能力から選ぶ"],"引数":{},"戻り値":{},"副作用":{}}
    def test_tie_broken_by_name_order(self):
        self.assertEqual(cap.best_ability_head({"zeta": 0.7, "alpha": 0.7}), "alpha")

    # {"責務":{"test_empty_error":"空の dict で ValueError になることを確かめる"},"処理":["空の dict を渡す"],"引数":{},"戻り値":{},"副作用":{}}
    def test_empty_error(self):
        with self.assertRaises(ValueError):
            cap.best_ability_head({})


class GapReportTest(unittest.TestCase):
    # {"責務":{"test_positive_gap_only":"目標に届かない能力の不足だけが出ることを確かめる"},"処理":["満たす能力と満たさない能力を混ぜて報告する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_positive_gap_only(self):
        gaps = cap.gap_report({"a": 0.9, "b": 0.3}, {"a": 0.8, "b": 0.5})
        self.assertEqual(sorted(gaps.keys()), ["b"])
        self.assertAlmostEqual(gaps["b"], 0.2)

    # {"責務":{"test_exceeding_target_not_reported":"目標を超えた能力が報告されないことを確かめる"},"処理":["得点が目標を超える場合を報告する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_exceeding_target_not_reported(self):
        self.assertEqual(cap.gap_report({"a": 1.0}, {"a": 0.5}), {})

    # {"責務":{"test_equal_to_target_not_reported":"得点が目標と同じ能力が報告されないことを確かめる"},"処理":["得点と目標が等しい場合を報告する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_equal_to_target_not_reported(self):
        self.assertEqual(cap.gap_report({"a": 0.5}, {"a": 0.5}), {})

    # {"責務":{"test_missing_ability_gap_is_target":"欠けた能力の不足が目標値と等しいことを確かめる"},"処理":["scores に無い能力を目標と比べる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_missing_ability_gap_is_target(self):
        gaps = cap.gap_report({}, {"c": 0.4})
        self.assertAlmostEqual(gaps["c"], 0.4)

    # {"責務":{"test_extra_scores_ignored":"目標に無い能力が報告に出ないことを確かめる"},"処理":["scores にだけある能力を含めて報告する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_extra_scores_ignored(self):
        self.assertEqual(cap.gap_report({"x": 0.1}, {}), {})

    # {"責務":{"test_gap_report_bad_value_error":"目標の値が範囲外のとき ValueError になることを確かめる"},"処理":["target に 1.5 を入れる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_gap_report_bad_value_error(self):
        with self.assertRaises(ValueError):
            cap.gap_report({"a": 0.1}, {"a": 1.5})


class IntegrateOkTest(unittest.TestCase):
    # {"責務":{"test_integrate_ok_true":"全目標を満たすとき True になることを確かめる"},"処理":["得点が目標以上の場合を判定する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_integrate_ok_true(self):
        self.assertTrue(cap.integrate_ok({"a": 0.9, "b": 0.6}, {"a": 0.8, "b": 0.6}))

    # {"責務":{"test_integrate_ok_false":"一つでも不足があれば False になることを確かめる"},"処理":["一能力だけ目標に届かない場合を判定する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_integrate_ok_false(self):
        self.assertFalse(cap.integrate_ok({"a": 0.9, "b": 0.1}, {"a": 0.8, "b": 0.6}))

    # {"責務":{"test_integrate_ok_empty_target":"目標が空なら True になることを確かめる"},"処理":["空の目標で判定する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_integrate_ok_empty_target(self):
        self.assertTrue(cap.integrate_ok({"a": 0.0}, {}))

    # {"責務":{"test_combine_then_gap":"合成した採点を目標と比べる流れを確かめる"},"処理":["二つの part を合成し、不足を求める"],"引数":{},"戻り値":{},"副作用":{}}
    def test_combine_then_gap(self):
        merged = cap.combine_scores([{"a": 1.0}, {"a": 0.0}], [1, 1])
        gaps = cap.gap_report(merged, {"a": 0.6})
        self.assertAlmostEqual(gaps["a"], 0.1)


if __name__ == "__main__":
    unittest.main()
