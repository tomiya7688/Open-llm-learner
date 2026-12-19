# 一括実行（train_all_op）の結果に、保存の上限（checkpoint_cap の apply_checkpoint_cap）で消した名前の一覧が入ることを確かめる試験（Z132）。
# 小さな設定（CPU・d_model 16・1 層・8 歩・2 歩ごとに保存）で、本物の学習を cli_pipeline.train_all_op 経由で動かす。
# 確かめること: (a) 件数の上限 2 では、保存 3 回（2・4・6 歩）のうち最も古い 2 歩の世代の名前が結果の checkpoint_cap_deleted に入る、(b) 結果の名前は実際に保存先から消えた世代と一致する、(c) 上限が 0 の時は checkpoint_cap_deleted が空の一覧になる（対照）。
# 標準ライブラリ unittest と torch のみ。ネットワークは使わず、一時フォルダだけを使う。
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


# {"責務":{"TrainAllCapReportTest":"train-all の結果に、件数の上限で消した世代の名前が入ることを、本物の小さな学習で確かめる"},"処理":["一時フォルダに学習用のテキストと出力先を用意する","学習の既定を小さな設定へ差し替える","train_all_op を上限を変えて実行し、結果の checkpoint_cap_deleted と保存先の世代を照らし合わせる"],"副作用":{"ファイル":"一時フォルダだけを書く"}}
class TrainAllCapReportTest(unittest.TestCase):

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

    # {"責務":{"_run_train_all_op":"件数の上限を差し替えて train_all_op を実行し、結果の辞書を返す"},"引数":{"cap_count":"件数の上限（cap_max_count）"},"戻り値":{"res":"train_all_op の結果の辞書"},"副作用":{"ファイル":"一時フォルダへ学習の成果物を書く"}}
    def _run_train_all_op(self, cap_count):
        cap = mock.patch.dict(trainer.DEFAULTS, {"cap_max_count": cap_count})
        cap.start()
        self.addCleanup(cap.stop)
        req = {"dataset": str(self.dataset), "out_dir": str(self.out_dir),
               "package_dir": str(self.package_dir), "arch": "gru"}
        return cli_pipeline.train_all_op(req)

    # {"責務":{"_steps":"保存先に残っている世代の反復数を昇順で返す"},"戻り値":{"steps":"反復数の一覧"}}
    def _steps(self):
        return sorted(step for step, *_ in cr.list_generations(str(self.out_dir)))

    # {"責務":{"test_cap_2_report_lists_deleted_oldest_generation":"件数の上限 2 の一括実行の結果に、消した最も古い 2 歩の世代の名前が入ることを確かめる"},"処理":["上限 2 で train_all_op を実行する","成功することを確かめる","checkpoint_cap_deleted が 2 歩の世代の名前 1 つだけであることを確かめる","その名前の世代が保存先から消え、4 と 6 歩が残ることを確かめる"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダへ学習の成果物を書く"}}
    def test_cap_2_report_lists_deleted_oldest_generation(self):
        res = self._run_train_all_op(cap_count=2)
        self.assertTrue(res["ok"], msg=f"一括実行が失敗: {res}")
        expected = cr.generation_name(2)
        self.assertEqual(res["checkpoint_cap_deleted"], [expected])
        self.assertEqual(self._steps(), [4, 6])
        self.assertFalse((self.out_dir / expected).exists())

    # {"責務":{"test_cap_0_report_is_empty":"件数の上限が 0 の一括実行の結果は、消した名前の一覧が空であることを確かめる（対照）"},"処理":["上限 0 で train_all_op を実行する","成功することを確かめる","checkpoint_cap_deleted が空の一覧であることを確かめる","保存した 3 世代（2・4・6 歩）が残ることを確かめる"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダへ学習の成果物を書く"}}
    def test_cap_0_report_is_empty(self):
        res = self._run_train_all_op(cap_count=0)
        self.assertTrue(res["ok"], msg=f"一括実行が失敗: {res}")
        self.assertEqual(res["checkpoint_cap_deleted"], [])
        self.assertEqual(self._steps(), [2, 4, 6])


if __name__ == "__main__":
    unittest.main()
