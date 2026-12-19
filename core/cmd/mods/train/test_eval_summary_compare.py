# gru（神経モデル）と ngram の評価の要約（cli_pipeline.eval_summary）を、同じキーの形で取り出せることの試験。
# 標準ライブラリ unittest のみ。学習・評価は行わず、評価の結果を偽物として渡すだけにする。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli_pipeline  # noqa: E402


# {"責務":{"_step_result":"評価の op と結果から、パイプラインの結果（steps の 1 件を持つ辞書）を組み立てる"},"引数":{"op":"評価の op の名前","result":"評価の op が返す辞書"},"戻り値":"eval_summary に渡す結果の辞書","副作用":{"ファイル":"なし"}}
def _step_result(op, result):
    return {"ok": True, "steps": [{"op": op, "ok": True, "result": result}]}


class EvalSummaryCompareTest(unittest.TestCase):
    # {"責務":{"test_gru_and_ngram_share_keys":"gru の要約と ngram の要約が、同じキー（op・loss・perplexity）を持つことを確かめる"},"処理":["gru の評価結果（loss・perplexity）と ngram の評価結果（nll・perplexity）を eval_summary に通す","両方の要約のキーの集合が同じであることを確かめる"],"戻り値":"なし（試験の合否）","副作用":{"ファイル":"なし"}}
    def test_gru_and_ngram_share_keys(self):
        gru = cli_pipeline.eval_summary(
            _step_result(cli_pipeline.NEURAL_EVAL_OP, {"loss": 0.5, "perplexity": 1.6487}), None)
        ngram = cli_pipeline.eval_summary(
            _step_result(cli_pipeline.EVAL_OP, {"nll": 0.5, "perplexity": 1.6487, "bytes": 200}), None)
        self.assertEqual(set(gru), {"op", "loss", "perplexity"})
        self.assertEqual(set(gru), set(ngram))

    # {"責務":{"test_values_are_extracted_the_same_way":"gru の loss と ngram の nll が、同じ loss のキーに同じ値として入ることを確かめる"},"処理":["同じ値（0.5・1.6487）を持つ gru と ngram の評価結果を通す","loss と perplexity の値が、両方とも同じになることを確かめる"],"戻り値":"なし（試験の合否）","副作用":{"ファイル":"なし"}}
    def test_values_are_extracted_the_same_way(self):
        gru = cli_pipeline.eval_summary(
            _step_result(cli_pipeline.NEURAL_EVAL_OP, {"loss": 0.5, "perplexity": 1.6487}), None)
        ngram = cli_pipeline.eval_summary(
            _step_result(cli_pipeline.EVAL_OP, {"nll": 0.5, "perplexity": 1.6487}), None)
        self.assertEqual(gru["loss"], ngram["loss"])
        self.assertEqual(gru["perplexity"], ngram["perplexity"])
        self.assertEqual(gru["op"], cli_pipeline.NEURAL_EVAL_OP)
        self.assertEqual(ngram["op"], cli_pipeline.EVAL_OP)

    # {"責務":{"test_skipped_shape_is_the_same":"評価を省いた時の要約が、gru と ngram で同じ形（skipped・reason）になることを確かめる"},"処理":["省いた理由を渡した時の要約を、gru と ngram の両方で作る","skipped と reason のキーと値が同じであることを確かめる"],"戻り値":"なし（試験の合否）","副作用":{"ファイル":"なし"}}
    def test_skipped_shape_is_the_same(self):
        reason = "理由の例"
        gru = cli_pipeline.eval_summary({"steps": []}, reason)
        ngram = cli_pipeline.eval_summary({"steps": []}, reason)
        self.assertEqual(gru, ngram)
        self.assertEqual(gru, {"skipped": True, "reason": reason})


if __name__ == "__main__":
    unittest.main()
