# tah_plan_eval の試験。標準ライブラリの unittest だけを使う（学習は 2 ステップ・dim 8・文書 4 件の小さい設定）。
# {"責務":{"module":"予算ごとの表の行数、予算外の行の扱い、main の出力を試験する"}}
import contextlib
import io
import json
import unittest

from tah_plan_eval import main, run_plan_eval

# 小さい設定（2 ステップ・頭 2・頭の次元 4 で dim 8・文脈 64）の試験用の共通値
_TEXTS = [
    "abcabcabc",
    "hello world",
    "今日は良い天気です",
    "the cat sat on the mat",
]
_BUDGETS = [0.000001, 1024.0]


class RunPlanEvalTest(unittest.TestCase):
    # {"責務":{"RunPlanEvalTest":"run_plan_eval の行数と予算外の扱いを試験する"}}

    # 行数は予算の数と一致し、予算外の行は学習を省いて「予算外」と書く
    def test_row_count_matches_budgets(self):
        rows = run_plan_eval(_TEXTS, _BUDGETS, 64, "MG", 2, 4, [0], 2)
        self.assertEqual(len(rows), len(_BUDGETS))
        # 1 バイト未満の予算は重みに足りないため予算外
        self.assertEqual(rows[0]["status"], "予算外")
        self.assertIsNone(rows[0]["planned_val_loss"])
        # 十分な予算の行は学習して、両方の損失と差を持つ
        self.assertEqual(rows[1]["status"], "実行")
        self.assertIsNotNone(rows[1]["planned_val_loss"])
        self.assertIsNotNone(rows[1]["fixed_val_loss"])
        self.assertAlmostEqual(
            rows[1]["difference"], rows[1]["planned_val_loss"] - rows[1]["fixed_val_loss"]
        )

    # 予算が 0 以下、または空の列は ValueError にする
    def test_rejects_bad_budgets(self):
        with self.assertRaises(ValueError):
            run_plan_eval(_TEXTS, [], 64, "MG", 2, 4, [0], 2)
        with self.assertRaises(ValueError):
            run_plan_eval(_TEXTS, [0], 64, "MG", 2, 4, [0], 2)

    # main は --out を省くと標準出力に JSON を出し、表の行数が予算の数と一致する
    def test_main_prints_table_to_stdout(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            main(["--seeds", "0", "--steps", "2", "--budgets-mb", "1024",
                  "--context", "64", "--layers", "MG", "--heads", "2", "--head-dim", "4"])
        payload = json.loads(buffer.getvalue())
        self.assertEqual(len(payload["表"]), 1)


if __name__ == "__main__":
    unittest.main()
