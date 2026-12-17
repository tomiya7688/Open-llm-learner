# tah_experiment の試験。標準ライブラリの unittest だけを使う（学習は 2 ステップ・dim 8 の小さい設定）。
# {"責務":{"module":"条件ごとの学習が辞書を返すこと、H2 の差が存在すること、main の出力、不正な入力の拒否を試験する"}}
import contextlib
import io
import json
import unittest

from tah_experiment import compare_conditions, main, run_condition

# 小さい設定（2 ステップ・dim 8・文書 4 件）の試験用の共通値
_TEXTS = [
    "abcabcabc",
    "hello world",
    "今日は良い天気です",
    "the cat sat on the mat",
]
_SMALL = {"steps": 2, "dim": 8, "heads": 2, "head_dim": 4, "pattern": "MG", "window": 4}


class RunConditionTest(unittest.TestCase):
    # {"責務":{"RunConditionTest":"run_condition の戻り値と不正な条件の拒否を試験する"}}

    # 両条件とも辞書を返し、検証損失と学習のステップ数を含む
    def test_returns_dict_for_both_conditions(self):
        for condition in ("shuffled", "easy_first"):
            result = run_condition(_TEXTS, condition, 0, **_SMALL)
            self.assertIsInstance(result, dict)
            self.assertIn("final_val_loss", result)
            self.assertEqual(result["steps"], 2)
            self.assertGreater(result["final_val_loss"], 0.0)

    # 知らない条件名は ValueError にする
    def test_rejects_unknown_condition(self):
        with self.assertRaises(ValueError):
            run_condition(_TEXTS, "random", 0, **_SMALL)


class CompareConditionsTest(unittest.TestCase):
    # {"責務":{"CompareConditionsTest":"compare_conditions の差（H2）の存在と、main の出力を試験する"}}

    # 両条件の要約と difference（compare の結果）が返る
    def test_difference_exists(self):
        result = compare_conditions(_TEXTS, [0, 1], **_SMALL)
        self.assertIn("shuffled", result)
        self.assertIn("easy_first", result)
        self.assertIn("difference", result)
        self.assertEqual(result["shuffled"]["n"], 2)
        self.assertIn("diff_mean", result["difference"])
        self.assertIn("diff_stdev_pooled", result["difference"])
        self.assertIn("ratio", result["difference"])

    # 空のシードの列は ValueError にする
    def test_rejects_empty_seeds(self):
        with self.assertRaises(ValueError):
            compare_conditions(_TEXTS, [], **_SMALL)

    # main は --out を省くと標準出力に JSON を出し、結果の差を含む
    def test_main_prints_json_to_stdout(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            main(["--seeds", "0", "--steps", "2", "--dim", "8", "--heads", "2",
                  "--head-dim", "4", "--pattern", "MG", "--window", "4"])
        payload = json.loads(buffer.getvalue())
        self.assertIn("difference", payload["結果"])


if __name__ == "__main__":
    unittest.main()
