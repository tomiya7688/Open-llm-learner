# train-all の --eval（W19）の試験。学習・パッケージ化・評価の op を偽物に差し替え、評価が学習の後に呼ばれ、結果が JSON に出ることを確かめる。
# 標準ライブラリ unittest のみ。実際の学習・評価は行わず、一時フォルダだけを使う。
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli_pipeline  # noqa: E402
import trainer  # noqa: E402


class CliPipelineEvalTest(unittest.TestCase):
    # {"責務":{"CliPipelineEvalTest":"train-all の --eval が学習の後に評価の op を呼び、結果を JSON に含めることを確かめる"},
    #  "処理":["偽物の op を trainer.OPS に差し替えて run_with_eval を呼ぶ","呼ばれた順、標準出力の JSON、終了コードを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.dataset = root / "c.txt"
        self.dataset.write_text("the quick brown fox. " * 10, encoding="utf-8")
        self.out_dir = root / "model"
        self.package_dir = root / "pkg"

    def tearDown(self):
        self._tmp.cleanup()

    def _argv(self, *extra):
        # {"責務":{"_argv":"train-all の引数の一覧を作る"},"引数":{"extra":"追加の引数"},"戻り値":"引数の一覧"}
        return ["train-all", "--dataset", str(self.dataset), "--out-dir", str(self.out_dir),
                "--package-dir", str(self.package_dir), *extra]

    def _run_with(self, argv, fail_on=None):
        # {"責務":{"_run_with":"偽物の op を差し替えて run_with_eval を呼び、呼ばれた記録・終了コード・標準出力を返す"},
        #  "処理":["各 op の偽物を作り、trainer.OPS に差し替える","run_with_eval を実行し、標準出力を取る"],
        #  "引数":{"argv":"引数の一覧","fail_on":"失敗させる op の名前（省略時は失敗させない）"},
        #  "戻り値":"(呼ばれた op と引数の一覧, 終了コード, 標準出力)"}
        calls = []

        def make(op, result):
            # {"責務":{"make":"op の偽物を作り、呼ばれた記録を残す"},"引数":{"op":"op の名前","result":"返す結果"},"戻り値":"偽物の関数"}
            def fake(args):
                calls.append((op, args))
                if op == fail_on:
                    raise ValueError(f"{op} が失敗しました")
                return result
            return fake

        fakes = {
            cli_pipeline.TRAIN_OP: make(cli_pipeline.TRAIN_OP, {"out_dir": str(self.out_dir)}),
            cli_pipeline.NEURAL_TRAIN_OP: make(cli_pipeline.NEURAL_TRAIN_OP, {"out_dir": str(self.out_dir)}),
            cli_pipeline.PACKAGE_OP: make(cli_pipeline.PACKAGE_OP, {"out_dir": str(self.package_dir)}),
            cli_pipeline.EVAL_OP: make(cli_pipeline.EVAL_OP, {"nll": 0.5, "perplexity": 1.6487, "bytes": 200}),
            cli_pipeline.NEURAL_EVAL_OP: make(cli_pipeline.NEURAL_EVAL_OP, {"loss": 0.5, "perplexity": 1.6487}),
            cli_pipeline.EXPORT_OP: make(cli_pipeline.EXPORT_OP, {"model_dir": str(self.out_dir)}),
        }
        out = io.StringIO()
        with mock.patch.dict(trainer.OPS, fakes), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(io.StringIO()):
            code = cli_pipeline.run_with_eval(argv)
        return calls, code, out.getvalue()

    def test_eval_runs_after_train_and_package_and_reports_loss_and_perplexity(self):
        # --eval を付けると、学習・パッケージ化の後に評価が呼ばれ、JSON の eval に loss と perplexity が入る
        calls, code, out = self._run_with(self._argv("--eval"))
        self.assertEqual(code, 0)
        self.assertEqual([op for op, _ in calls],
                         [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP, cli_pipeline.EVAL_OP])
        eval_args = calls[2][1]
        self.assertEqual(eval_args, {"model_dir": str(self.out_dir), "dataset": str(self.dataset)})
        report = json.loads(out)
        self.assertTrue(report["ok"])
        self.assertEqual(report["eval"], {"op": cli_pipeline.EVAL_OP, "loss": 0.5, "perplexity": 1.6487})

    def test_without_eval_flag_nothing_is_evaluated_and_output_has_no_eval_key(self):
        # --eval が無い時は評価を呼ばず、従来どおり eval の項目も出さない
        calls, code, out = self._run_with(self._argv())
        self.assertEqual(code, 0)
        self.assertNotIn(cli_pipeline.EVAL_OP, [op for op, _ in calls])
        self.assertNotIn("eval", json.loads(out))

    def test_gru_with_eval_runs_evaluate_op_after_train_and_package(self):
        # gru も評価する（方針）。学習・パッケージ化の後に trainer の evaluate op を呼び、loss と perplexity を JSON に出す
        calls, code, out = self._run_with(self._argv("--arch", "gru", "--eval"))
        self.assertEqual(code, 0)
        self.assertEqual([op for op, _ in calls],
                         [cli_pipeline.NEURAL_TRAIN_OP, cli_pipeline.PACKAGE_OP, cli_pipeline.NEURAL_EVAL_OP])
        self.assertEqual(calls[2][1], {"model_dir": str(self.out_dir), "dataset": str(self.dataset)})
        report = json.loads(out)
        self.assertTrue(report["ok"])
        self.assertEqual(report["eval"], {"op": cli_pipeline.NEURAL_EVAL_OP, "loss": 0.5, "perplexity": 1.6487})

    def test_evaluation_failure_returns_1(self):
        # 評価が失敗したら、終了コードは 1 で、標準出力の ok は false になる
        calls, code, out = self._run_with(self._argv("--eval"), fail_on=cli_pipeline.EVAL_OP)
        self.assertEqual(code, 1)
        self.assertFalse(json.loads(out)["ok"])

    def test_eval_step_is_inserted_before_export(self):
        # 配信がある時も、評価は配信より前（学習・パッケージ化の後）に入る
        calls, code, _ = self._run_with(self._argv("--eval", "--export-target", "ollama",
                                                   "--export-dir", str(self.out_dir / "x")))
        self.assertEqual(code, 0)
        self.assertEqual([op for op, _ in calls],
                         [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP, cli_pipeline.EVAL_OP, cli_pipeline.EXPORT_OP])


if __name__ == "__main__":
    unittest.main()
