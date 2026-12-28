# score_aggregate の試験（Issue #48）。標準ライブラリの unittest だけを使う。
import unittest

import score_aggregate


# {"責務":"score_aggregate の正規化と集約の振る舞いを確かめる試験","処理":["正規化の範囲・丸め・不正な入力を確かめる","集約の三つの欠損モードと重み・検査の誤りを確かめる"],"引数":{},"戻り値":"なし（unittest の結果）","副作用":"なし","エラー":"振る舞いが違う時は試験が失敗する"}
class ScoreAggregateTest(unittest.TestCase):
    # 正規化: 範囲内は線形に割る
    def test_normalize_linear_inside_range(self):
        self.assertAlmostEqual(score_aggregate.normalize(5, 0, 10), 0.5)

    # 正規化: 下限ちょうどは 0、上限ちょうどは 1
    def test_normalize_endpoints(self):
        self.assertEqual(score_aggregate.normalize(0, 0, 10), 0.0)
        self.assertEqual(score_aggregate.normalize(10, 0, 10), 1.0)

    # 正規化: 範囲外は端に丸める
    def test_normalize_clamps_outside(self):
        self.assertEqual(score_aggregate.normalize(-3, 0, 10), 0.0)
        self.assertEqual(score_aggregate.normalize(42, 0, 10), 1.0)

    # 正規化: 負の範囲でも動く
    def test_normalize_negative_range(self):
        self.assertAlmostEqual(score_aggregate.normalize(-1, -2, 2), 0.25)

    # 正規化: 下限が上限以上なら拒否する
    def test_normalize_rejects_bad_range(self):
        with self.assertRaises(ValueError):
            score_aggregate.normalize(1, 5, 5)
        with self.assertRaises(ValueError):
            score_aggregate.normalize(1, 6, 5)

    # 正規化: 数でない・有限でない値は拒否する
    def test_normalize_rejects_non_finite_and_bool(self):
        with self.assertRaises(ValueError):
            score_aggregate.normalize(float("nan"), 0, 1)
        with self.assertRaises(ValueError):
            score_aggregate.normalize(float("inf"), 0, 1)
        with self.assertRaises(ValueError):
            score_aggregate.normalize(True, 0, 1)
        with self.assertRaises(ValueError):
            score_aggregate.normalize("0.5", 0, 1)

    # 集約: 重み付き平均を返す（全て揃っている時）
    def test_aggregate_weighted_mean(self):
        result = score_aggregate.aggregate({"a": 1.0, "b": 0.0}, {"a": 3, "b": 1})
        self.assertAlmostEqual(result["score"], 0.75)
        self.assertEqual(result["used"], 2)
        self.assertEqual(result["missing"], [])

    # 集約 skip: 欠損を除き、残りの重みで再正規化する
    def test_aggregate_skip_renormalizes(self):
        result = score_aggregate.aggregate(
            {"a": 0.2, "b": None, "c": 0.8}, {"a": 1, "b": 5, "c": 1}, missing="skip"
        )
        self.assertAlmostEqual(result["score"], 0.5)
        self.assertEqual(result["used"], 2)
        self.assertEqual(result["missing"], ["b"])

    # 集約 skip が既定の動作である
    def test_aggregate_default_is_skip(self):
        result = score_aggregate.aggregate({"a": None, "b": 0.6}, {"a": 1, "b": 1})
        self.assertAlmostEqual(result["score"], 0.6)
        self.assertEqual(result["missing"], ["a"])

    # 集約 zero: 欠損を 0 として数える
    def test_aggregate_zero_counts_missing_as_zero(self):
        result = score_aggregate.aggregate(
            {"a": 1.0, "b": None}, {"a": 1, "b": 1}, missing="zero"
        )
        self.assertAlmostEqual(result["score"], 0.5)
        self.assertEqual(result["used"], 2)
        self.assertEqual(result["missing"], ["b"])

    # 集約 error: 欠損があれば日本語のメッセージで拒否する
    def test_aggregate_error_rejects_missing(self):
        with self.assertRaises(ValueError) as ctx:
            score_aggregate.aggregate({"a": 1.0, "b": None}, {"a": 1, "b": 1}, missing="error")
        self.assertIn("欠けています", str(ctx.exception))

    # 集約 error: 欠損がなければ通常どおり計算する
    def test_aggregate_error_passes_when_complete(self):
        result = score_aggregate.aggregate({"a": 1.0, "b": 0.0}, {"a": 1, "b": 1}, missing="error")
        self.assertAlmostEqual(result["score"], 0.5)

    # 集約: 欠損の扱いの名前が三つ以外なら拒否する
    def test_aggregate_rejects_unknown_missing_mode(self):
        with self.assertRaises(ValueError):
            score_aggregate.aggregate({"a": 1.0}, {"a": 1}, missing="ignore")

    # 集約: 全て欠損（skip）で使う重みの合計が 0 になるなら拒否する
    def test_aggregate_skip_all_missing_rejected(self):
        with self.assertRaises(ValueError):
            score_aggregate.aggregate({"a": None}, {"a": 1}, missing="skip")

    # 集約: 使う名前の重みの合計が 0 なら拒否する
    def test_aggregate_zero_total_weight_rejected(self):
        with self.assertRaises(ValueError):
            score_aggregate.aggregate({"a": 0.5, "b": 0.5}, {"a": 0, "b": 0})

    # 集約: 負の重みは拒否する
    def test_aggregate_rejects_negative_weight(self):
        with self.assertRaises(ValueError):
            score_aggregate.aggregate({"a": 0.5}, {"a": -1})

    # 集約: 有限でない評価値・重みは拒否する
    def test_aggregate_rejects_non_finite_values(self):
        with self.assertRaises(ValueError):
            score_aggregate.aggregate({"a": float("inf")}, {"a": 1})
        with self.assertRaises(ValueError):
            score_aggregate.aggregate({"a": 0.5}, {"a": float("nan")})

    # 集約: 評価値のある名前に重みがなければ拒否する
    def test_aggregate_rejects_missing_weight_key(self):
        with self.assertRaises(ValueError) as ctx:
            score_aggregate.aggregate({"a": 0.5, "b": 0.5}, {"a": 1})
        self.assertIn("重みがありません", str(ctx.exception))

    # 集約: 評価値が空の辞書なら拒否する
    def test_aggregate_rejects_empty_scores(self):
        with self.assertRaises(ValueError):
            score_aggregate.aggregate({}, {})

    # 集約: scores や weights が辞書でなければ拒否する
    def test_aggregate_rejects_non_dict(self):
        with self.assertRaises(ValueError):
            score_aggregate.aggregate([0.5], {"a": 1})
        with self.assertRaises(ValueError):
            score_aggregate.aggregate({"a": 0.5}, [1])

    # 集約: 評価値は真偽値を受け付けない
    def test_aggregate_rejects_bool_score(self):
        with self.assertRaises(ValueError):
            score_aggregate.aggregate({"a": True}, {"a": 1})

    # 集約: 評価値のない名前の重みは無視し、戻り値に影響させない
    def test_aggregate_ignores_extra_weight_keys_with_valid_values(self):
        result = score_aggregate.aggregate({"a": 0.4}, {"a": 1, "x": 9})
        self.assertAlmostEqual(result["score"], 0.4)
        self.assertEqual(result["used"], 1)

    # 集約: 重みが 0 の名前は平均に影響しない
    def test_aggregate_zero_weight_does_not_contribute(self):
        result = score_aggregate.aggregate({"a": 0.9, "b": 0.1}, {"a": 1, "b": 0})
        self.assertAlmostEqual(result["score"], 0.9)


if __name__ == "__main__":
    unittest.main()
