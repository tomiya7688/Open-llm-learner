# 学習画面の train-all（cli_pipeline.train_all_op）を、偽物を使わず小さな N-gram の実学習で通す試験（Y86）。
# 確かめること: (a) 時間帯（過去の時刻に設定）の外では N-gram の実学習が止まり、ngram.json を書かない、(b) パッケージ化と配信を作らず、結果に理由 outside_window を出す、
# (c) 時間帯の内では同じ要求で実学習が完了し、パッケージまで作られる（時間帯の判定だけで止まっていることの対照）。
# 標準ライブラリ unittest のみ。学習の op は差し替えず、時計（trainer.read_gate_hour）だけを固定する。一時フォルダだけを使う。
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli_pipeline  # noqa: E402
import trainer  # noqa: E402

PAST_WINDOW = {"start": 1, "end": 3}  # 過去の時刻の時間帯（固定の時計 12 時は外）
INSIDE_HOUR = 2  # 時間帯の内の時刻（対照の試験用）
OUTSIDE_HOUR = 12  # 時間帯の外の時刻
# {"責務":{"TrainAllRealWindowTest":"train-all の実学習が時間帯の外で止まり、パッケージと配信を作らず理由 outside_window を返すことを、実際の N-gram 学習で確かめる"},"処理":["一時フォルダに小さなコーパスと出力先を用意する","時計を固定して時間帯の外・内で train_all_op を実行する","成果物の有無と結果の理由を確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダに書く（後始末で消す）"}}
class TrainAllRealWindowTest(unittest.TestCase):

    # {"責務":{"setUp":"試験ごとに一時フォルダ・小さなコーパス・要求の辞書を作る"},"処理":["コーパスを書く","出力先・パッケージ・配信の場所を一時フォルダ直下に決める"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダにコーパスを書く"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        corpus = root / "c.txt"
        corpus.write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        self.root = root
        self.out_dir = root / "model"
        self.package_dir = root / "pkg"
        self.export_dir = root / "export"
        self.req = {
            "dataset": str(corpus),
            "out_dir": str(self.out_dir),
            "package_dir": str(self.package_dir),
            "run_window": PAST_WINDOW,
        }

    # {"責務":{"tearDown":"試験で作った一時フォルダを消す"},"処理":["一時フォルダを片付ける"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダを消す"}}
    def tearDown(self):
        self._tmp.cleanup()

    # {"責務":{"_run_at":"時計を指定の時に固定して train_all_op を実行する"},"処理":["trainer.read_gate_hour を指定の時に差し替える","train_all_op を呼び、結果を返す"],"引数":{"hour":"固定する時（0〜23）","req":"train_all_op の要求"},"戻り値":{"res":"train_all_op の結果"},"副作用":{"ファイル":"学習の成果物（時間帯の内のみ）"}}
    def _run_at(self, hour, req):
        with mock.patch.object(trainer, "read_gate_hour", return_value=hour):
            return cli_pipeline.train_all_op(req)

    # {"責務":{"test_outside_window_real_ngram_pauses_without_package_or_export":"時間帯の外で実学習が止まり、成果物・パッケージ・配信を作らず理由を返すことを確かめる"},"処理":["配信つきの要求を時間帯の外（12 時）で実行する","結果の止まり・理由・省いた手順を確かめる","ngram.json・パッケージ・配信の書き出し先が無いことを確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
    def test_outside_window_real_ngram_pauses_without_package_or_export(self):
        req = dict(self.req, export_target="ollama", export_dir=str(self.export_dir))
        res = self._run_at(OUTSIDE_HOUR, req)
        self.assertFalse(res["ok"])
        self.assertTrue(res["paused"])
        self.assertEqual(res["reason"], "outside_window")
        self.assertEqual(res["skipped"], [cli_pipeline.PACKAGE_OP, cli_pipeline.EXPORT_OP])
        self.assertEqual(len(res["steps"]), 1)  # 報告は学習の段階の 1 件だけ
        self.assertEqual(res["steps"][0]["op"], cli_pipeline.TRAIN_OP)
        self.assertEqual(res["steps"][0]["result"]["reason"], "outside_window")
        self.assertIsNone(res["artifacts"]["package_dir"])
        self.assertIsNone(res["artifacts"]["export_dir"])
        self.assertEqual(res["artifacts"]["model_dir"], str(self.out_dir))
        self.assertFalse((self.out_dir / "ngram.json").exists())  # 実学習は表を書かずに止まる
        self.assertFalse(self.package_dir.exists())
        self.assertFalse(self.export_dir.exists())

    # {"責務":{"test_inside_window_real_ngram_completes_and_packages":"同じ要求を時間帯の内（2 時）で実行すると、実学習が完了しパッケージが作られることを確かめる（対照）"},"処理":["時間帯の内（2 時）で train_all_op を実行する","止まりが無く成功し、ngram.json とパッケージが作られることを確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダに ngram.json とパッケージを書く"}}
    def test_inside_window_real_ngram_completes_and_packages(self):
        res = self._run_at(INSIDE_HOUR, self.req)
        self.assertTrue(res["ok"])
        self.assertNotIn("paused", res)
        self.assertEqual([s["op"] for s in res["steps"]], [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP])
        self.assertTrue((self.out_dir / "ngram.json").is_file())
        self.assertTrue(self.package_dir.exists())
        self.assertEqual(res["artifacts"]["package_dir"], str(self.package_dir))


if __name__ == "__main__":
    unittest.main()
