# train-all の --arch gru（W11）の試験。学習の op（ngram_train・train）とパッケージ化の op を偽物に差し替え、
# --arch gru の時は神経モデルの学習（train）が先に呼ばれ、既定は今までどおり ngram_train のままであることを確かめる。
# 標準ライブラリ unittest のみ。実際の学習は行わず、一時フォルダだけを使う。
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


class CliPipelineGruTest(unittest.TestCase):
    # {"責務":{"CliPipelineGruTest":"train-all の --arch gru が神経モデルの学習を先に呼び、既定は n-gram の学習のままであることを確かめる"},
    #  "処理":["偽物の op を trainer.OPS に差し替えて run を呼ぶ","呼ばれた op の順と引数を確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに学習用のテキストと出力先を用意する"},"処理":["一時フォルダを作る","学習用のテキストを書く"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダ"}}
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.dataset = root / "c.txt"
        self.dataset.write_text("the quick brown fox. " * 10, encoding="utf-8")
        self.out_dir = root / "model"
        self.package_dir = root / "pkg"

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを片付ける"},"処理":["一時フォルダを消す"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを削除"}}
        self._tmp.cleanup()

    def _argv(self, *extra):
        # {"責務":{"_argv":"train-all の引数の一覧を作る"},"引数":{"extra":"追加の引数"},"戻り値":"引数の一覧"}
        return ["train-all", "--dataset", str(self.dataset), "--out-dir", str(self.out_dir),
                "--package-dir", str(self.package_dir), *extra]

    def _run(self, argv):
        # {"責務":{"_run":"学習と配布の op を記録用の偽物に差し替えて run を呼ぶ"},"引数":{"argv":"引数の一覧"},"戻り値":"(呼ばれた (op, 引数) の一覧, 終了コード)"}
        calls = []

        def make(op):
            # {"責務":{"make":"op の偽物を作り、呼ばれた記録を残す"},"引数":{"op":"op の名前"},"戻り値":"引数を受けて結果を返す関数"}
            def fake(args):
                calls.append((op, args))
                return {"out_dir": args.get("out_dir", "")}
            return fake

        names = (cli_pipeline.TRAIN_OP, cli_pipeline.NEURAL_TRAIN_OP, cli_pipeline.PACKAGE_OP)
        fakes = {op: make(op) for op in names}
        with mock.patch.dict(trainer.OPS, fakes), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            code = cli_pipeline.run(argv)
        return calls, code

    def test_arch_gru_runs_neural_train_before_package(self):
        # --arch gru なら神経モデルの学習（train）が arch=gru で呼ばれ、その後にパッケージ化が続く
        calls, code = self._run(self._argv("--arch", "gru"))
        self.assertEqual(code, 0)
        self.assertEqual([op for op, _ in calls], [cli_pipeline.NEURAL_TRAIN_OP, cli_pipeline.PACKAGE_OP])
        self.assertEqual(calls[0][1], {"dataset": str(self.dataset), "out_dir": str(self.out_dir), "arch": "gru"})
        self.assertEqual(calls[1][1]["roles"], {"conversation": str(self.out_dir)})

    def test_default_arch_keeps_ngram_train(self):
        # 引数に --arch が無ければ、今までどおり n-gram の学習（ngram_train）が呼ばれる
        calls, code = self._run(self._argv())
        self.assertEqual(code, 0)
        self.assertEqual([op for op, _ in calls], [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP])
        self.assertEqual(calls[0][1]["order"], 3)

    def test_unknown_arch_is_rejected_without_running(self):
        # 未知の --arch は何も実行せず、引数の誤り（2）にする
        calls, code = self._run(self._argv("--arch", "lstm"))
        self.assertEqual((calls, code), ([], 2))


if __name__ == "__main__":
    unittest.main()
