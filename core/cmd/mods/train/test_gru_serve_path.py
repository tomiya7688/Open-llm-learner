#!/usr/bin/env python3
# --arch gru の学習結果が、パッケージ化（package_build）を経て配信の応答（package_run）まで通り、応答の文字列が空でないことを確かめる試験。
# 小さな設定（d_model 16・1 層・5 歩）で実際に学習するので、CPU で数秒で終わる。ネットワークには接続しない。
# {"責務":{"GruServePathTest":"gru の学習→パッケージ化→応答の一本道が通り、応答文字列が空でないことを確かめる"}, "処理":["一時フォルダに小さな学習用テキストを置く","train-all と同じ手順（cli_pipeline.build_spec）を --arch gru で作り、学習の設定だけ小さくする","pipeline_run_op で学習とパッケージ化を実行する","package_run で text の応答を作り、文字列が空でないことを見る"], "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダのみ（終了時に削除）"}}
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli_pipeline  # noqa: E402
import package  # noqa: E402
import trainer  # noqa: E402

# 試験を速くするための小さな学習設定（gru の形だけを確かめ、品質は問わない）
SMALL_TRAIN_CONFIG = {
    "arch": "gru", "d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4,
    "steps": 5, "log_every": 5, "eval_every": 5, "device": "cpu",
}


class GruServePathTest(unittest.TestCase):
    # {"責務":{"GruServePathTest":"--arch gru の学習結果が配信の応答（package_run）まで通り、応答文字列が空でないことを確かめる"}, "処理":["一時フォルダに学習用テキスト・出力先・パッケージ先を用意する","小さな設定の gru の手順を組んで実行する","パッケージの応答を作って中身を確かめる"], "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに学習用テキストと出力先・パッケージ先を用意する"},"処理":["一時フォルダを作る","学習用テキストを書く","出力先とパッケージ先のパスを決める"],"引数":[],"戻り値":"なし","副作用":{"ファイル":"一時フォルダ"}}
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.dataset = root / "corpus.txt"
        self.dataset.write_text("the quick brown fox. " * 10, encoding="utf-8")
        self.out_dir = root / "model"
        self.package_dir = root / "pkg"

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを片付ける"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":"なし","副作用":{"ファイル":"一時フォルダを削除"}}
        self._tmp.cleanup()

    def _build_small_gru_spec(self):
        # {"責務":{"_build_small_gru_spec":"train-all と同じ --arch gru の手順を作り、学習の設定だけ小さくする"},"処理":["train-all の引数を解析する","cli_pipeline.build_spec で手順を作る","学習の手順の設定を小さな値で上書きする"],"引数":[],"戻り値":{"spec":"pipeline_run_op に渡す手順の辞書"},"副作用":{"ファイル":"なし"}}
        argv = ["--dataset", str(self.dataset), "--out-dir", str(self.out_dir),
                "--package-dir", str(self.package_dir), "--arch", "gru"]
        spec = cli_pipeline.build_spec(cli_pipeline.build_parser().parse_args(argv))
        spec["steps"][0]["args"].update(SMALL_TRAIN_CONFIG)  # 学習の段階（train）だけ小さくする
        return spec

    def test_gru_train_package_and_respond(self):
        # gru の学習とパッケージ化が成功し、package_run の応答の文字列が空でない
        spec = self._build_small_gru_spec()
        with contextlib.redirect_stdout(io.StringIO()):  # 学習の進み（EVENT 行）は試験の出力に出さない
            res = trainer.pipeline_run_op({"spec": spec})
        self.assertTrue(res.get("ok"), res)
        self.assertEqual([s["op"] for s in res["steps"]], [cli_pipeline.NEURAL_TRAIN_OP, cli_pipeline.PACKAGE_OP])
        self.assertEqual(res["steps"][0]["result"]["arch"], "gru")
        self.assertTrue((self.package_dir / "package.json").is_file())

        reply = package.package_run({"package_dir": str(self.package_dir), "kind": "text",
                                     "text": "the quick", "max_new_tokens": 8})
        self.assertEqual(reply["kind"], "text")
        self.assertIsInstance(reply["text"], str)
        self.assertGreater(len(reply["text"]), 0, "応答の文字列が空です")


if __name__ == "__main__":
    unittest.main()
