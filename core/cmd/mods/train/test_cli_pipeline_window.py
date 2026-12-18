# cli_pipeline の --window（W18）の試験。学習の op を偽物に差し替え、時間帯が学習の段階の run_window に届くことと、誤りは学習の前に止まることを確かめる。
# 標準ライブラリ unittest のみ。実際の学習・配信は行わず、一時フォルダだけを使う。
# {"責務":{"CliPipelineWindowTest":"train-all の --window が学習の段階の run_window になり、無い時は従来どおりであることを確かめる"},
#  "処理":["偽物の op を trainer.OPS に差し替えて run_with_window を呼ぶ","学習の段階の args に run_window が入るか、入らないかを確かめる","形の誤った --window は学習の op を呼ばずに終了コード 2 にする"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli_pipeline  # noqa: E402
import trainer  # noqa: E402


class _Recorder:
    # {"責務":{"_Recorder":"呼ばれた op の名前と引数を順に記録する"},
    #  "処理":["op の名前と引数を calls に積む","結果として out_dir を返す"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}

    def __init__(self):
        self.calls = []

    def make(self, op):
        # {"責務":{"make":"op の偽物を作る"},"引数":{"op":"op の名前"},"戻り値":"引数を受けて結果を返す関数"}
        def fake(args):
            self.calls.append((op, args))
            return {"ok": True, "out_dir": args.get("out_dir", "")}
        return fake


class CliPipelineWindowTest(unittest.TestCase):
    # {"責務":{"CliPipelineWindowTest":"--window の橋渡しと、誤りの拒否を個別に確かめる"},
    #  "処理":["各試験を個別に行う"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}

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

    def _run(self, argv):
        # {"責務":{"_run":"偽物の op を差し替えて run_with_window を呼び、呼ばれた記録と終了コードを返す"},"引数":{"argv":"引数"},"戻り値":"(記録の一覧, 終了コード, 標準出力)"}
        rec = _Recorder()
        fakes = {op: rec.make(op) for op in (cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP, cli_pipeline.EXPORT_OP, cli_pipeline.NEURAL_TRAIN_OP)}
        out = io.StringIO()
        with mock.patch.dict(trainer.OPS, fakes), contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = cli_pipeline.run_with_window(argv)
        return rec.calls, code, out.getvalue()

    def test_window_reaches_train_step_as_run_window(self):
        # --window 22-7 は学習の段階の run_window（start 22・end 7）になり、パッケージ化は従来どおり続く
        calls, code, out = self._run(self._argv("--window", "22-7"))
        self.assertEqual(code, 0)
        self.assertEqual([op for op, _ in calls], [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP])
        self.assertEqual(calls[0][1]["run_window"], {"start": 22, "end": 7})
        self.assertNotIn("run_window", calls[1][1])
        self.assertIn('"ok": true', out)

    def test_window_reaches_gru_train_step(self):
        # --arch gru の学習の段階にも run_window が入る
        calls, code, _ = self._run(self._argv("--arch", "gru", "--window", "9-17"))
        self.assertEqual(code, 0)
        self.assertEqual(calls[0][0], cli_pipeline.NEURAL_TRAIN_OP)
        self.assertEqual(calls[0][1]["run_window"], {"start": 9, "end": 17})

    def test_without_window_spec_is_unchanged(self):
        # --window が無ければ run_window は入らず、従来どおりに実行される
        calls, code, _ = self._run(self._argv())
        self.assertEqual(code, 0)
        self.assertNotIn("run_window", calls[0][1])
        self.assertEqual([op for op, _ in calls], [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP])

    def test_window_can_come_before_required_args(self):
        # --window の位置が先頭でも後ろでも、値は run_window として取り出される
        calls, code, _ = self._run(["train-all", "--window", "22-7", *self._argv()[1:]])
        self.assertEqual(code, 0)
        self.assertEqual(calls[0][1]["run_window"], {"start": 22, "end": 7})

    def test_bad_window_is_rejected_before_any_op(self):
        # 形の誤った --window（区切りが無い・値が無い）は、学習の op を呼ばずに終了コード 2 にする
        for bad in (["--window", "22"], ["--window", "abc"], ["--window"]):
            calls, code, _ = self._run(self._argv(*bad))
            self.assertEqual(code, 2, bad)
            self.assertEqual(calls, [], bad)

    def test_parse_window_accepts_hour_pairs(self):
        # 開始-終了 の形（1〜2 桁の数字）は、start と end の int にする
        self.assertEqual(cli_pipeline.parse_window("22-7"), {"start": 22, "end": 7})
        self.assertEqual(cli_pipeline.parse_window("0-23"), {"start": 0, "end": 23})

    def test_parse_window_rejects_other_forms(self):
        # 区切りが無い・符号がある・空の値は ValueError にする
        for bad in ("22", "22:00-07:00", "-1-5", "", None):
            with self.assertRaises(ValueError, msg=str(bad)):
                cli_pipeline.parse_window(bad)

    def test_add_window_to_spec_none_keeps_spec(self):
        # window が None なら spec は変わらない
        spec = {"steps": [{"op": "x", "args": {"a": 1}}]}
        self.assertEqual(cli_pipeline.add_window_to_spec(spec, None), {"steps": [{"op": "x", "args": {"a": 1}}]})


if __name__ == "__main__":
    unittest.main()
