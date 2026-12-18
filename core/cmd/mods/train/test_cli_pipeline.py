# cli_pipeline（train-all・W6）の試験。学習・パッケージ化・配信の op を偽物に差し替え、順に呼ばれることと、失敗で止まることを確かめる。
# 標準ライブラリ unittest のみ。実際の学習・配信は行わず、一時フォルダだけを使う。
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli_pipeline  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402


class _Recorder:
    # {"責務":{"_Recorder":"呼ばれた op の名前と引数を順に記録し、指定された op だけ失敗させる"},
    #  "処理":["op の名前と引数を calls に積む","fail_on の op は ValueError を送出する"],
    #  "引数":{"fail_on":"失敗させる op の名前（省略時は失敗させない）"},"戻り値":"なし","副作用":{"ファイル":"なし"}}

    def __init__(self, fail_on=None):
        self.calls = []
        self.fail_on = fail_on

    def make(self, op):
        # {"責務":{"make":"op の偽物を作る"},"引数":{"op":"op の名前"},"戻り値":"引数を受けて結果を返す関数"}
        def fake(args):
            self.calls.append((op, args))
            if op == self.fail_on:
                raise ValueError(f"{op} が失敗しました")
            return {"out_dir": args.get("out_dir", "")}
        return fake


class CliPipelineTest(unittest.TestCase):
    # {"責務":{"CliPipelineTest":"train-all が学習・パッケージ化・配信を既存の op で順に呼び、失敗で止まることを確かめる"},
    #  "処理":["偽物の op を trainer.OPS に差し替えて呼ぶ","呼ばれた順と引数を確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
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

    def _run_with(self, argv, fail_on=None):
        # {"責務":{"_run_with":"偽物の op を差し替えて run を呼び、呼ばれた記録と終了コードを返す"},"引数":{"argv":"引数","fail_on":"失敗させる op"},"戻り値":"(記録の一覧, 終了コード, 標準出力)"}
        rec = _Recorder(fail_on)
        fakes = {op: rec.make(op) for op in (cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP, cli_pipeline.EXPORT_OP)}
        out = io.StringIO()
        with mock.patch.dict(trainer.OPS, fakes), contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = cli_pipeline.run(argv)
        return rec.calls, code, out.getvalue()

    def test_train_then_package_then_export_are_called_in_order(self):
        # 学習 → パッケージ化 → 配信の順に呼ばれ、成果物のフォルダが次の手順へ渡る
        calls, code, out = self._run_with(self._argv("--export-target", "ollama", "--export-dir", str(self.export_dir)))
        self.assertEqual(code, 0)
        self.assertEqual([op for op, _ in calls], [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP, cli_pipeline.EXPORT_OP])
        self.assertEqual(calls[0][1]["out_dir"], str(self.out_dir))
        self.assertEqual(calls[1][1]["roles"], {"conversation": str(self.out_dir)})
        self.assertEqual(calls[2][1]["model_dir"], str(self.out_dir))
        self.assertEqual(calls[2][1]["target"], "ollama")
        self.assertIn('"ok": true', out)

    def test_export_is_skipped_without_target(self):
        # 配信の指定が無ければ、学習とパッケージ化だけを行う
        calls, code, _ = self._run_with(self._argv())
        self.assertEqual(code, 0)
        self.assertEqual([op for op, _ in calls], [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP])

    def test_failure_in_package_stops_before_export(self):
        # パッケージ化が失敗したら配信は呼ばれず、終了コードは 1
        calls, code, out = self._run_with(self._argv("--export-target", "lm_studio", "--export-dir", str(self.export_dir)),
                                          fail_on=cli_pipeline.PACKAGE_OP)
        self.assertEqual(code, 1)
        self.assertEqual([op for op, _ in calls], [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP])
        self.assertIn('"ok": false', out)

    def test_bad_arguments_return_2_without_running(self):
        # 必須の引数が無い、または配信に書き出し先が無い時は、何も実行せず 2 を返す
        calls, code, _ = self._run_with(["train-all", "--dataset", str(self.dataset)])
        self.assertEqual((calls, code), ([], 2))
        calls, code, _ = self._run_with(self._argv("--export-target", "ollama"))
        self.assertEqual((calls, code), ([], 2))

    def test_serve_main_dispatches_train_all_without_serving(self):
        # serve_main の起動口から train-all が実行され、配信サーバーは起動しない
        rec = _Recorder()
        fakes = {op: rec.make(op) for op in (cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP)}
        with mock.patch.dict(trainer.OPS, fakes), mock.patch.object(serve_main, "build_server") as build, \
                contextlib.redirect_stdout(io.StringIO()):
            code = serve_main.main(self._argv())
        self.assertEqual(code, 0)
        self.assertEqual([op for op, _ in rec.calls], [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP])
        build.assert_not_called()


if __name__ == "__main__":
    unittest.main()
