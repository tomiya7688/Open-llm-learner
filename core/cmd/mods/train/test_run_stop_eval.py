"""評価と取得の停止要求の試験（N307）。

評価は成果物とデータの読み込み・予測を差し替え、実際の学習や通信はしない。
取得は通信を差し替え、途中のファイルが消えることを見る。試験の中で作るファイルは一時フォルダだけに書く。
"""
import contextlib
import io
import os
import shutil
import tempfile
import unittest
from unittest import mock

import crf
import img2txt
import linear_text
import model_fetch
import ranker
import run_stop
import trainer


# {"責務":{"TestRunStopEval":"評価の停止要求（crf・linear）と、取得の停止（model_fetch）を、停止が見えた・見えない・登録が消えた・取得が止まった、の四つの場面で確かめる"},
#  "処理":["一時フォルダを作り、終わったら消す","登録簿を空に戻す","評価の読み込みと予測は差し替え、停止の印だけを変える"],
#  "補足":"標準出力の EVENT 行は捨てる。実際の学習・通信はしない"}
class TestRunStopEval(unittest.TestCase):

    # {"責務":{"setUp":"試験ごとに一時フォルダを作る"},"副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="stop_eval_")

    # {"責務":{"tearDown":"試験ごとに一時フォルダを消し、登録簿を空に戻す"},"副作用":{"ファイル":"一時フォルダを消す","メモリ":"登録簿を空にする"}}
    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)
        with run_stop.STOP_LOCK:
            run_stop.ACTIVE_RUNS.clear()

    # {"責務":{"_run_crf":"crf の読み込み・系列・復号を差し替えて crf_evaluate を一度回し、結果を返す（全部正解のラベル A）"},
    #  "処理":["成果物はラベル（A・B）だけを持つ形にする","系列は三文字と二文字の正解 A の列にする","復号は全部 0（A）を返す","標準出力は捨てる"],
    #  "引数":{"req":"crf_evaluate に渡す要求"},"戻り値":{"result":"crf_evaluate の結果"}}
    def _run_crf(self, req):
        seqs = [[("x", "A"), ("y", "A"), ("z", "A")], [("x", "A"), ("y", "A")]]
        with mock.patch.object(crf, "load", return_value=(["A", "B"],)), \
                mock.patch.object(crf, "read_sequences", return_value=seqs), \
                mock.patch.object(crf, "decode", side_effect=lambda model, chars: [0] * len(chars)), \
                contextlib.redirect_stdout(io.StringIO()):
            return crf.crf_evaluate(req)

    # {"責務":{"test_crf_stop_is_seen":"登録の中で停止の印が立っていると、crf の評価は一系列目の前で止まり、停止の印を付けて返す"},
    #  "処理":["登録して印を取り出し、先に立てる","評価を呼び、停止の印と文字数 0 を確かめる","正解率は None になることを確かめる"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"}}
    def test_crf_stop_is_seen(self):
        out_dir = os.path.join(self.root, "crf_stop")
        with run_stop.run_registered(out_dir) as ev:
            ev.set()
            result = self._run_crf({"model_dir": out_dir, "dataset": "unused"})
        self.assertTrue(result.get("stopped"))
        self.assertEqual(result["chars"], 0)
        self.assertIsNone(result["accuracy"])

    # {"責務":{"test_crf_stop_not_seen":"登録が無い（印が立たない）時は、評価は最後まで回り、停止の印は付かない"},
    #  "処理":["登録せずに評価を呼ぶ","停止の要求が見えないことを確かめる","全文字が正解の 1.0 で、文字数が 5 であることを確かめる"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"}}
    def test_crf_stop_not_seen(self):
        self.assertFalse(run_stop.stop_requested())
        result = self._run_crf({"model_dir": "unused", "dataset": "unused"})
        self.assertNotIn("stopped", result)
        self.assertEqual(result["chars"], 5)
        self.assertEqual(result["accuracy"], 1.0)

    # {"責務":{"test_linear_stop_is_seen":"登録の中で停止の印が立っていると、分類の評価は一行目の前で止まり、停止の印を付けて返す"},
    #  "処理":["行と予測を差し替え、登録して印を先に立てる","評価を呼び、停止の印と行数 0 を確かめる"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"}}
    def test_linear_stop_is_seen(self):
        out_dir = os.path.join(self.root, "linear_stop")
        with mock.patch.object(linear_text, "load", return_value={}), \
                mock.patch.object(linear_text, "read_rows", return_value=[("A", "a"), ("A", "b")]), \
                mock.patch.object(linear_text, "predict_one", return_value=("A", 0.9)):
            with run_stop.run_registered(out_dir) as ev:
                ev.set()
                with contextlib.redirect_stdout(io.StringIO()):
                    result = linear_text.linear_evaluate({"model_dir": out_dir, "dataset": "unused"})
        self.assertTrue(result.get("stopped"))
        self.assertEqual(result["rows"], 0)

    # {"責務":{"test_registration_is_cleared":"評価や取得が終わった後（失敗でも）、登録と停止の印は残らない"},
    #  "処理":["登録して印を立て、with を抜ける","登録簿から宛先が消え、停止の要求も見えなくなることを確かめる","例外で抜けた後も同じことを確かめる"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"}}
    def test_registration_is_cleared(self):
        out_dir = os.path.join(self.root, "cleared")
        key = run_stop.run_key(out_dir)
        with run_stop.run_registered(out_dir) as ev:
            ev.set()
            self.assertIn(key, run_stop.ACTIVE_RUNS)
            self.assertTrue(run_stop.stop_requested())
        self.assertNotIn(key, run_stop.ACTIVE_RUNS)
        self.assertFalse(run_stop.stop_requested())
        with self.assertRaises(RuntimeError):
            with run_stop.run_registered(out_dir):
                raise RuntimeError("評価の途中で失敗")
        self.assertNotIn(key, run_stop.ACTIVE_RUNS)

    # {"責務":{"test_fetch_returns_stopped":"取得の途中で停止要求が来ると、途中のファイルは消え、停止を伝える ValueError になる"},
    #  "処理":["通信を差し替え、二回目の読み込みで停止の印を立てる","取得を呼び、停止の ValueError を確かめる","途中のファイルが残らないことを確かめる"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"}}
    def test_fetch_returns_stopped(self):
        out_dir = os.path.join(self.root, "fetch")
        key = run_stop.run_key(out_dir)
        calls = {"n": 0}

        # {"責務":{"_read":"取得の読み込みを模す。二回目の前に、この取得の停止の印を立てる"},"引数":{"size":"読む大きさ"},"戻り値":{"chunk":"バイト列"}}
        def _read(size):
            calls["n"] += 1
            if calls["n"] == 1:
                return b"part-one"
            run_stop.ACTIVE_RUNS[key].set()
            return b"part-two"

        resp = mock.MagicMock()
        resp.__enter__.return_value = resp
        resp.read.side_effect = _read
        with mock.patch.object(model_fetch.urllib.request, "urlopen", return_value=resp):
            with self.assertRaises(ValueError) as cm:
                model_fetch.download("https://example.invalid", "repo", "main", "w.bin", out_dir, retries=0)
        self.assertIn("停止要求", str(cm.exception))
        self.assertFalse(os.path.exists(os.path.join(out_dir, "w.bin")))
        self.assertNotIn(key, run_stop.ACTIVE_RUNS)

    # {"責務":{"test_dispatch_crf_eval_stops":"POST /ops の宛先（trainer.OPS）から呼んだ crf の評価が、実行中に立った停止の印で止まり、停止の結果を返す（N307）"},
    #  "処理":["読み込みの差し替えの中で、登録された宛先の印を立てる（評価の実行中に要求が来た状況）","trainer.OPS の crf_evaluate を呼ぶ","停止の結果（stopped・文字数 0）と EVENT の行を確かめ、登録が残らないことを確かめる"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"}}
    def test_dispatch_crf_eval_stops(self):
        model_dir = os.path.join(self.root, "crf_dispatch")
        key = run_stop.run_key(model_dir)

        # {"責務":{"_read":"評価の読み込みを模す。登録の後に呼ばれるので、ここで停止の印を立てる"},"引数":{"path":"データのパス"},"戻り値":{"系列":"文字と正解の列"}}
        def _read(path):
            run_stop.ACTIVE_RUNS[key].set()
            return [[("x", "A"), ("y", "A")]]

        out = io.StringIO()
        with mock.patch.object(crf, "load", return_value=(["A", "B"],)), \
                mock.patch.object(crf, "read_sequences", side_effect=_read), \
                mock.patch.object(crf, "decode", side_effect=lambda model, chars: [0] * len(chars)), \
                contextlib.redirect_stdout(out):
            result = trainer.OPS["crf_evaluate"]({"model_dir": model_dir, "dataset": "unused"})
        self.assertTrue(result.get("stopped"))
        self.assertEqual(result["chars"], 0)
        self.assertIn('"kind": "crf_eval"', out.getvalue())
        self.assertNotIn(key, run_stop.ACTIVE_RUNS)

    # {"責務":{"test_dispatch_ranker_eval_stops":"POST /ops の宛先（trainer.OPS）から呼んだ順位付けの評価が、実行中に立った停止の印で一問目の前に止まる（N307）"},
    #  "処理":["データの読み込みの差し替えの中で、登録された宛先の印を立てる","trainer.OPS の ranker_evaluate を呼ぶ","問いの数 0 と top1 の None、停止の印を確かめる"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"}}
    def test_dispatch_ranker_eval_stops(self):
        model_dir = os.path.join(self.root, "ranker_dispatch")
        key = run_stop.run_key(model_dir)

        # {"責務":{"_read_pairs":"評価の読み込みを模す。登録の後に呼ばれるので、ここで停止の印を立てる"},"引数":{"path":"データのパス"},"戻り値":{"組":"問い・候補・正解の列"}}
        def _read_pairs(path):
            run_stop.ACTIVE_RUNS[key].set()
            return [("q1", "c1", 1), ("q1", "c2", 0)]

        out = io.StringIO()
        with mock.patch.object(ranker, "_load", return_value={"weights": {}, "bias": 0.0}), \
                mock.patch.object(ranker, "_read_pairs", side_effect=_read_pairs), \
                contextlib.redirect_stdout(out):
            result = trainer.OPS["ranker_evaluate"]({"model_dir": model_dir, "dataset": "unused"})
        self.assertTrue(result.get("stopped"))
        self.assertEqual(result["queries"], 0)
        self.assertIsNone(result["top1_accuracy"])
        self.assertIn('"kind": "ranker_eval"', out.getvalue())
        self.assertNotIn(key, run_stop.ACTIVE_RUNS)

    # {"責務":{"test_dispatch_img2txt_eval_stops":"POST /ops の宛先（trainer.OPS）から呼んだ img2txt の評価が、実行中に立った停止の印で一行目の前に止まり、停止の結果を返し、登録が残らない（N307）"},
    #  "処理":["成果物の読み込み（img2txt._load）を差し替え、読み込みの中で登録された宛先の印を立てる","データは一行だけの一時ファイルにする","trainer.OPS の img2txt_evaluate を呼ぶ","停止の結果（stopped・examples 0）と EVENT の行、登録が残らないことを確かめる"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"},
    #  "補足":"成果物を実際に読むと学習済みの重みが要るため、読み込みだけを最小の仮の値（何もしないモデル）に差し替える。停止は行の前に見るので、モデルも画像の処理も呼ばれない"}
    def test_dispatch_img2txt_eval_stops(self):
        model_dir = os.path.join(self.root, "img2txt_dispatch")
        key = run_stop.run_key(model_dir)
        dataset = os.path.join(self.root, "img2txt_eval.json")
        with open(dataset, "w", encoding="utf-8") as f:
            f.write('[{"pixels": [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], "text": "a"}]')

        # {"責務":{"_load_stub":"img2txt の成果物の読み込みを模す。登録の後に呼ばれるので、ここで停止の印を立て、仮のモデルを返す"},"引数":{"model_dir":"成果物のフォルダ"},"戻り値":{"model":"呼ばれない仮のモデル・channels・vit_dir"}}
        def _load_stub(model_dir_arg):
            run_stop.ACTIVE_RUNS[key].set()
            return None, 1, None

        out = io.StringIO()
        with mock.patch.object(img2txt, "_load", side_effect=_load_stub), \
                contextlib.redirect_stdout(out):
            result = trainer.OPS["img2txt_evaluate"]({"model_dir": model_dir, "dataset": dataset})
        self.assertTrue(result.get("stopped"))
        self.assertEqual(result["examples"], 0)
        self.assertIsNone(result["nll_per_byte"])
        self.assertIsNone(result["perplexity"])
        self.assertIn('"kind": "img2txt_eval"', out.getvalue())
        self.assertNotIn(key, run_stop.ACTIVE_RUNS)
        self.assertFalse(run_stop.stop_requested())


if __name__ == "__main__":
    unittest.main()
