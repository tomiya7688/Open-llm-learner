# 一括実行（train-all）の学習の保存で、チェックポイントの件数の上限（cap_max_count）が適用されることを確かめる試験（Z126）。
# 小さな設定（CPU・d_model 16・1 層・8 歩・2 歩ごとに保存）で、本物の学習を cli_pipeline.run_with_window 経由で動かす。
# 確かめること: (a) 終了コードが 0 で学習・パッケージ化が成功する、(b) 保存の 3 回のうち件数の上限 2 で最も古い世代だけが消え、最新の 2 世代が残る、(c) 上限が 0 の時は同じ一括実行で何も消さない（対照）。
# 標準ライブラリ unittest と torch のみ。ネットワークは使わず、一時フォルダだけを使う。
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_retention as cr  # noqa: E402
import cli_pipeline  # noqa: E402
import trainer  # noqa: E402

# 小さな設定。学習の既定を、試験が速く終わり、保存が 3 回（2・4・6 歩）行われる値に差し替える
SMALL_CFG = {
    "arch": "gru",
    "d_model": 16,
    "n_layer": 1,
    "steps": 8,
    "context": 16,
    "batch_size": 4,
    "log_every": 8,
    "eval_every": 8,
    "checkpoint_every": 2,
    "device": "cpu",
    "checkpoint_keep_last": 10,  # 既存の保持で消えないよう大きくし、消すのは件数の上限だけにする
    "checkpoint_keep_best": False,
    "checkpoint_max_bytes": 0,
    "checkpoint_min_free_bytes": 0,
}


# {"責務":{"TrainAllCheckpointCapTest":"train-all の学習の保存に件数の上限が適用され、上限が 0 の時は何も消さないことを、本物の小さな学習で確かめる"},"処理":["一時フォルダに学習用のテキストと出力先を用意する","学習の既定を小さな設定と上限で差し替える","train-all を実行して保存された世代を調べる"],"副作用":{"ファイル":"一時フォルダだけを書く"}}
class TrainAllCheckpointCapTest(unittest.TestCase):

    # {"責務":{"setUp":"一時フォルダに学習用のテキストと出力先を用意し、学習の既定を小さな設定へ差し替える"},"処理":["一時フォルダを作る","学習用のテキストを書く","既定の差し替えを開始する"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.dataset = root / "c.txt"
        self.dataset.write_text("the quick brown fox jumps over the lazy dog. " * 60, encoding="utf-8")
        self.out_dir = root / "model"
        self.package_dir = root / "pkg"
        self._cfg = mock.patch.dict(trainer.DEFAULTS, SMALL_CFG)
        self._cfg.start()

    # {"責務":{"tearDown":"差し替えた既定を戻し、一時フォルダを消す"},"処理":["既定の差し替えを戻す","一時フォルダを消す"],"戻り値":"なし","副作用":{"ファイル":"一時フォルダを消す"}}
    def tearDown(self):
        self._cfg.stop()
        self._tmp.cleanup()

    # {"責務":{"_run_train_all":"train-all（gru・評価なし）を実行し、標準出力の結果を辞書で返す"},"引数":{"cap_count":"件数の上限（cap_max_count）"},"戻り値":{"report":"一括実行の結果の辞書"}}
    def _run_train_all(self, cap_count):
        # 件数の上限だけを差し替えて、一括実行の学習の保存に適用させる
        self._cfg_cap = mock.patch.dict(trainer.DEFAULTS, {"cap_max_count": cap_count})
        self._cfg_cap.start()
        self.addCleanup(self._cfg_cap.stop)
        argv = ["train-all", "--dataset", str(self.dataset), "--out-dir", str(self.out_dir),
                "--package-dir", str(self.package_dir), "--arch", "gru"]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli_pipeline.run_with_window(argv)
        self.assertEqual(code, 0, msg=buf.getvalue())
        return json.loads(buf.getvalue().strip().splitlines()[-1])

    # {"責務":{"_steps":"保存先に残っている世代の反復数を昇順で返す"},"戻り値":{"steps":"反復数の一覧"}}
    def _steps(self):
        return sorted(step for step, *_ in cr.list_generations(str(self.out_dir)))

    # {"責務":{"test_train_all_count_cap_deletes_oldest_generation":"件数の上限 2 の一括実行で、保存 3 回（2・4・6 歩）のうち最も古い 2 歩の世代が消え、最新の 4 と 6 が残ることを確かめる"},"処理":["上限 2 で train-all を実行する","成功し、パッケージ化まで完了することを確かめる","残る世代が 4 と 6 だけか確かめる","最新の checkpoint.pt が残ることを確かめる"]}
    def test_train_all_count_cap_deletes_oldest_generation(self):
        report = self._run_train_all(cap_count=2)
        self.assertTrue(report["ok"], msg=f"一括実行が失敗: {report}")
        self.assertEqual(self._steps(), [4, 6])
        self.assertTrue((self.out_dir / "checkpoint.pt").exists())

    # {"責務":{"test_train_all_disabled_cap_keeps_every_generation":"件数の上限が 0 の一括実行では、保存した 3 世代（2・4・6 歩）をすべて残すことを確かめる（対照）"},"処理":["上限 0 で train-all を実行する","成功することを確かめる","残る世代が 2・4・6 歩の 3 つか確かめる"]}
    def test_train_all_disabled_cap_keeps_every_generation(self):
        report = self._run_train_all(cap_count=0)
        self.assertTrue(report["ok"], msg=f"一括実行が失敗: {report}")
        self.assertEqual(self._steps(), [2, 4, 6])


if __name__ == "__main__":
    unittest.main()
