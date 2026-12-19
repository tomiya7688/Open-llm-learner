# cli_pipeline の run_with_window・run_with_eval が時間帯の外で止まった時の試験（Y85）。学習の op を偽物に差し替え、止まったら後続（パッケージ化・評価・配信）を呼ばず、paused・reason・skipped を結果に出すことを確かめる。
# 標準ライブラリ unittest のみ。実際の学習・配信は行わず、一時フォルダだけを使う。
# {"責務":{"CliPipelinePauseTest":"時間帯の外で止まった時に後続の op を作らず、止まりの理由を結果に出すことと、止まらない時は従来どおりであることを確かめる"},"処理":["学習の op の偽物が outside_window で止まる結果を返すようにする","run_with_window・run_with_eval を呼び、呼ばれた op の一覧と終了コードと標準出力を見る","止まった時は学習だけが呼ばれ、paused・reason・skipped が出ることを確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}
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


# {"責務":{"_fake_ops":"op の偽物の一覧を作る。学習の op は止まりの結果（paused_by_gate・reason）を返す"},"処理":["呼ばれた op の名前を calls に積む","学習の op は paused_by_gate と reason を持つ結果を返す（時間帯の外で止まった時の形）","それ以外の op は ok の結果を返す"],"引数":{"train_result":"学習の op が返す結果の辞書"},"戻り値":"(calls, 偽物の op の辞書)","副作用":{"ファイル":"なし"}}
def _fake_ops(train_result):
    calls = []

    def make(op):
        # {"責務":{"make":"op の偽物を作る"},"引数":{"op":"op の名前"},"戻り値":"引数を受けて結果を返す関数"}
        def fake(args):
            calls.append(op)
            if op in (cli_pipeline.TRAIN_OP, cli_pipeline.NEURAL_TRAIN_OP):
                return dict(train_result)
            return {"ok": True}
        return fake

    fakes = {op: make(op) for op in (cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP, cli_pipeline.EXPORT_OP,
                                     cli_pipeline.NEURAL_TRAIN_OP, cli_pipeline.EVAL_OP)}
    return calls, fakes


# {"責務":{"CliPipelinePauseTest":"時間帯の外で止まった時の後続の省略と、結果の形を確かめる"},"処理":["各試験を個別に行う"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}
class CliPipelinePauseTest(unittest.TestCase):

    def setUp(self):
        # 一時フォルダに学習用のテキストを置く（学習の op は偽物なので中身は読まれない）
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.dataset = root / "c.txt"
        self.dataset.write_text("the quick brown fox. " * 10, encoding="utf-8")
        self.out_dir = root / "model"
        self.package_dir = root / "pkg"
        self.export_dir = root / "export"

    def tearDown(self):
        self._tmp.cleanup()

    def _argv(self, *extra):
        # {"責務":{"_argv":"train-all の引数の一覧を作る"},"引数":{"extra":"追加の引数"},"戻り値":"引数の一覧"}
        return ["train-all", "--dataset", str(self.dataset), "--out-dir", str(self.out_dir),
                "--package-dir", str(self.package_dir), *extra]

    def _run(self, runner, argv, train_result):
        # {"責務":{"_run":"偽物の op を差し替えて指定の入口を呼び、呼ばれた op の一覧・終了コード・標準出力を返す"},"引数":{"runner":"run_with_window か run_with_eval","argv":"引数","train_result":"学習の結果"},"戻り値":"(呼ばれた op の一覧, 終了コード, 標準出力)"}
        calls, fakes = _fake_ops(train_result)
        out = io.StringIO()
        with mock.patch.dict(trainer.OPS, fakes), contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = runner(argv)
        return calls, code, out.getvalue()

    def test_window_pause_stops_before_package(self):
        # --window で時間帯の外なら、学習だけが呼ばれ、パッケージ化は作らない。結果に paused・reason・skipped が出る
        paused = {"ok": False, "paused_by_gate": True, "reason": "outside_window"}
        calls, code, out = self._run(cli_pipeline.run_with_window, self._argv("--window", "22-7"), paused)
        self.assertEqual(calls, [cli_pipeline.TRAIN_OP])
        self.assertEqual(code, 1)
        result = json.loads(out)
        self.assertFalse(result["ok"])
        self.assertTrue(result["paused"])
        self.assertEqual(result["reason"], "outside_window")
        self.assertEqual(result["skipped"], [cli_pipeline.PACKAGE_OP])

    def test_window_pause_with_export_skips_export_too(self):
        # 配信の指定があっても、止まったら配信も作らず、skipped に両方の名前が入る
        paused = {"ok": False, "paused_by_gate": True, "reason": "outside_window"}
        argv = self._argv("--window", "22-7", "--export-target", "ollama", "--export-dir", str(self.export_dir))
        calls, code, out = self._run(cli_pipeline.run_with_window, argv, paused)
        self.assertEqual(calls, [cli_pipeline.TRAIN_OP])
        self.assertEqual(json.loads(out)["skipped"], [cli_pipeline.PACKAGE_OP, cli_pipeline.EXPORT_OP])

    def test_eval_pause_skips_eval_package_and_export(self):
        # --eval でも、時間帯の外で止まったら評価・パッケージ化・配信を呼ばず、理由を結果に出す
        paused = {"ok": False, "paused_by_gate": True, "reason": "outside_window"}
        argv = self._argv("--window", "22-7", "--eval", "--export-target", "ollama", "--export-dir", str(self.export_dir))
        calls, code, out = self._run(cli_pipeline.run_with_eval, argv, paused)
        self.assertEqual(calls, [cli_pipeline.TRAIN_OP])
        self.assertEqual(code, 1)
        result = json.loads(out)
        self.assertTrue(result["paused"])
        self.assertEqual(result["reason"], "outside_window")
        self.assertEqual(result["skipped"], [cli_pipeline.PACKAGE_OP, cli_pipeline.EVAL_OP, cli_pipeline.EXPORT_OP])
        self.assertTrue(result["eval"]["skipped"])  # 評価を行っていないので、損失は出さない
        self.assertNotIn("loss", result["eval"])

    def test_no_pause_keeps_all_steps_and_no_skipped(self):
        # 止まらない時は従来どおり全部の段階を実行し、paused・skipped は出ない
        done = {"ok": True}
        calls, code, out = self._run(cli_pipeline.run_with_window, self._argv("--window", "22-7"), done)
        self.assertEqual(calls, [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP])
        self.assertEqual(code, 0)
        result = json.loads(out)
        self.assertTrue(result["ok"])
        self.assertNotIn("paused", result)
        self.assertNotIn("skipped", result)
        self.assertEqual([s["index"] for s in result["steps"]], [1, 2])


if __name__ == "__main__":
    unittest.main()
