# 学習の種類 gru の一括実行（train-all --arch gru --eval）が、学習から評価まで通ることを確かめる試験（Z93）。
# 小さな設定（CPU・d_model 16・1 層・5 歩）で本物の学習を動かし、評価の結果が空でないことを見る。
# 確かめること: (a) 終了コードが 0 で、学習・パッケージ化が成功する、(b) 評価が省かれず、損失と困惑度の値が入る。
# 標準ライブラリ unittest と torch のみ。ネットワークは使わず、一時フォルダだけを使う。
import contextlib
import io
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli_pipeline  # noqa: E402
import trainer  # noqa: E402

# 小さな設定。学習の既定（d_model 64・2 層・200 歩）を、試験が速く終わる値に差し替える
SMALL_CFG = {
    "arch": "gru",
    "d_model": 16,
    "n_layer": 1,
    "steps": 5,
    "context": 16,
    "batch_size": 4,
    "log_every": 5,
    "eval_every": 5,
    "device": "cpu",
}


class TrainAllGruEvalTest(unittest.TestCase):
    # {"責務":{"TrainAllGruEvalTest":"train-all の --arch gru --eval が学習と評価を通し、評価の結果が空でないことを確かめる"},"処理":["一時フォルダに学習用のテキストを書く","DEFAULTS を小さな設定に差し替える","run_with_eval を --arch gru --eval で呼ぶ","終了コードと出力の評価の要点を確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに学習用のテキストと出力先を用意し、学習の既定を小さな設定へ差し替える"},"処理":["一時フォルダを作る","学習用のテキストを書く（評価の窓が取れる長さ）","DEFAULTS を SMALL_CFG で一時的に上書きする"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダ"}}
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.dataset = root / "c.txt"
        self.dataset.write_text("the quick brown fox jumps over the lazy dog. " * 60, encoding="utf-8")
        self.out_dir = root / "model"
        self.package_dir = root / "pkg"
        self._cfg = mock.patch.dict(trainer.DEFAULTS, SMALL_CFG)
        self._cfg.start()

    def tearDown(self):
        # {"責務":{"tearDown":"差し替えた既定を戻し、一時フォルダを消す"},"処理":["DEFAULTS の差し替えを戻す","一時フォルダを消す"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを削除"}}
        self._cfg.stop()
        self._tmp.cleanup()

    # {"責務":{"test_gru_train_all_runs_train_then_eval_with_nonempty_result":"gru の一括実行が学習→パッケージ化→評価を通し、評価の結果（損失・困惑度）が数値で返ることを確かめる"},"処理":["train-all の引数を組む","run_with_eval を呼び終了コードを見る","出力の最後の行を JSON として読み、学習・パッケージ化・評価の手順が順に成功したことを確かめる","評価の損失が有限の正の数、困惑度が有限で 1 以上であることを確かめる","成果物（モデルの出力先）に書かれたファイルがあることを確かめる"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダ"},"エラー":"評価が省かれる・空になる・数値でない時は AssertionError"}
    def test_gru_train_all_runs_train_then_eval_with_nonempty_result(self):
        # gru の一括実行は終了コード 0 で、評価を省かず、損失と困惑度の値を出す
        argv = ["train-all", "--dataset", str(self.dataset), "--out-dir", str(self.out_dir),
                "--package-dir", str(self.package_dir), "--arch", "gru", "--eval"]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli_pipeline.run_with_eval(argv)
        self.assertEqual(code, 0, msg=buf.getvalue())
        report = json.loads(buf.getvalue().strip().splitlines()[-1])
        self.assertTrue(report["ok"])
        # 手順は 学習 → パッケージ化 → 評価 の順に、すべて成功していること
        steps = report["steps"]
        ops = [s.get("op") for s in steps]
        self.assertIn(cli_pipeline.NEURAL_EVAL_OP, ops, msg=f"評価の手順が無い: {ops}")
        self.assertTrue(all(s.get("ok") for s in steps), msg=f"失敗した手順がある: {steps}")
        eval_index = ops.index(cli_pipeline.NEURAL_EVAL_OP)
        self.assertGreater(eval_index, 0, msg=f"評価が学習より前にある: {ops}")
        self.assertEqual(ops[eval_index - 1], ops[1], msg=f"評価の前の手順が想定と違う: {ops}")
        # 評価の要点は省かれず、損失と困惑度が数値で入る
        ev = report["eval"]
        self.assertFalse(ev.get("skipped"), msg=f"評価が省かれた: {ev}")
        self.assertEqual(ev.get("op"), cli_pipeline.NEURAL_EVAL_OP)
        self.assertIsNotNone(ev.get("loss"), msg=f"評価の損失が空: {ev}")
        self.assertIsInstance(ev["loss"], float, msg=f"評価の損失が数値でない: {ev}")
        self.assertTrue(math.isfinite(ev["loss"]))
        self.assertGreater(ev["loss"], 0.0, msg=f"評価の損失が正でない: {ev}")
        self.assertIsNotNone(ev.get("perplexity"), msg=f"評価の困惑度が空: {ev}")
        self.assertIsInstance(ev["perplexity"], float, msg=f"評価の困惑度が数値でない: {ev}")
        self.assertTrue(math.isfinite(ev["perplexity"]))
        self.assertGreaterEqual(ev["perplexity"], 1.0, msg=f"困惑度が 1 未満: {ev}")
        # 学習の成果物（モデルの出力先）に実ファイルが書かれていること
        written = [p for p in self.out_dir.rglob("*") if p.is_file()]
        self.assertTrue(written, msg="モデルの出力先に成果物が無い")

    # {"責務":{"test_gru_eval_perplexity_is_exp_of_loss":"gru の評価で返る困惑度が、損失（自然対数）の指数と一致することを確かめる"},"処理":["train-all を --eval 付きで実行し、評価の要点を取り出す","困惑度が exp(損失) と相対誤差 1e-6 以内で一致することを確かめる"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダ"},"エラー":"一致しない時は AssertionError"}
    def test_gru_eval_perplexity_is_exp_of_loss(self):
        # 損失は自然対数なので、困惑度は exp(損失) と一致する
        argv = ["train-all", "--dataset", str(self.dataset), "--out-dir", str(self.out_dir),
                "--package-dir", str(self.package_dir), "--arch", "gru", "--eval"]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli_pipeline.run_with_eval(argv)
        self.assertEqual(code, 0, msg=buf.getvalue())
        ev = json.loads(buf.getvalue().strip().splitlines()[-1])["eval"]
        expected = math.exp(ev["loss"])
        self.assertTrue(math.isclose(ev["perplexity"], expected, rel_tol=1e-6),
                        msg=f"困惑度 {ev['perplexity']} が exp(損失) {expected} と一致しない")

if __name__ == "__main__":
    unittest.main()
