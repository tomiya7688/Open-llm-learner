# /ops/stop の並行呼出しの試験（U495）。実際のスレッドで、二重起動の拒否と停止の印の持ち越しなしを確かめる。
# {"責務":{"StopThreadsTest":"学習スレッドと HTTP の停止要求を並行に走らせ、競合の挙動を確かめる"},
#  "処理":["学習を progress の通知で止めておき、その間に同じ out_dir の二重起動と並行の停止要求を行う","停止後の次の学習が止まらないことを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く","通信":"ループバックのポートを開く"}}
import http.client
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ngram  # noqa: E402
import package  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw", "log_every": 1}


class StopThreadsTest(unittest.TestCase):
    # {"責務":{"setUpClass":"一時フォルダ・学習データ・サーバーを一度だけ用意する"},"引数":[],"戻り値":"なし"}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.data = os.path.join(cls.tmp.name, "data.txt")
        Path(cls.data).write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        model = os.path.join(cls.tmp.name, "m")
        ngram.ngram_train({"dataset": cls.data, "out_dir": model, "order": 3})
        pkg = os.path.join(cls.tmp.name, "pkg")
        os.makedirs(pkg)
        package.package_build({"out_dir": pkg, "roles": {"conversation": model}})
        cls.token = "t" * 16
        cls.srv = serve_main.build_server("package", pkg, "127.0.0.1", 0, token=cls.token)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    # {"責務":{"tearDownClass":"サーバーを止め、一時フォルダを消す"},"引数":[],"戻り値":"なし"}
    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    # {"責務":{"_stop"},"処理":["POST /ops/stop を送る"],"引数":{"out_dir":"止めたい out_dir"},"戻り値":"accepted の真偽"}
    def _stop(self, out_dir):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        conn.request("POST", "/ops/stop", body=json.dumps({"out_dir": out_dir}).encode(),
                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + self.token})
        resp = conn.getresponse()
        doc = json.loads(resp.read())
        conn.close()
        self.assertEqual(resp.status, 200)
        return doc["accepted"]

    # {"責務":{"_start_held"},"処理":["学習を別スレッドで始め、最初の progress で release を待たせる","始まるまで待つ"],
    #  "引数":{"out":"out_dir","steps":"step 数"},"戻り値":"(スレッド, 結果の辞書, release の Event, 元の emit)"}
    def _start_held(self, out, steps):
        started, release, box = threading.Event(), threading.Event(), {}
        orig = trainer.emit

        def hook(ev, data):
            orig(ev, data)
            if ev == "progress" and not started.is_set():
                started.set()
                release.wait(30)  # 試験が許すまで学習を止めておく

        def run():
            try:
                box["res"] = trainer.train(dict(BASE, dataset=self.data, out_dir=out, steps=steps))
            except Exception as exc:  # 結果の確認用に持ち帰る
                box["err"] = exc

        trainer.emit = hook
        th = threading.Thread(target=run)
        th.start()
        self.assertTrue(started.wait(30))
        return th, box, release, orig

    # {"責務":{"test_double_start_rejected_and_concurrent_stops"},
    #  "処理":["実行中の out_dir への二重起動は入力の誤りで拒否される","別の out_dir は並行に動ける","多数のスレッドから同時に停止を要求しても全て受け付けられ、学習は 1 回だけ止まる","止まった後の停止要求は拒否される"]}
    def test_double_start_rejected_and_concurrent_stops(self):
        out = os.path.join(self.tmp.name, "a")
        th, box, release, orig = self._start_held(out, 20)
        try:
            with self.assertRaises(trainer.InputError):
                trainer.train(dict(BASE, dataset=self.data, out_dir=out, steps=2))
            self.assertIn(trainer.stop_key(out), trainer.ACTIVE_RUNS)  # 拒否されても本体の登録は残る
            results = []
            ths = [threading.Thread(target=lambda: results.append(self._stop(out))) for _ in range(8)]
            for t in ths:
                t.start()
            for t in ths:
                t.join(30)
            self.assertEqual(results, [True] * 8)
        finally:
            release.set()
            th.join(60)
            trainer.emit = orig
        self.assertNotIn("err", box)
        self.assertTrue(box["res"]["stopped"])
        self.assertEqual(trainer.ACTIVE_RUNS, {})
        self.assertFalse(self._stop(out))  # 終わった学習への停止は受け付けない

    # {"責務":{"test_stop_not_carried_over_to_next_train"},
    #  "処理":["停止した学習の後、同じ out_dir の学習が止まらず完走する","停止要求が実行前に来ても無視される"]}
    def test_stop_not_carried_over_to_next_train(self):
        out = os.path.join(self.tmp.name, "b")
        self.assertFalse(self._stop(out))  # 開始前の停止は持ち越されない
        th, box, release, orig = self._start_held(out, 20)
        try:
            self.assertTrue(self._stop(out))
        finally:
            release.set()
            th.join(60)
            trainer.emit = orig
        self.assertTrue(box["res"]["stopped"])
        res = trainer.train(dict(BASE, dataset=self.data, out_dir=out, steps=3))
        self.assertNotIn("stopped", res)
        self.assertEqual(trainer.ACTIVE_RUNS, {})


if __name__ == "__main__":
    unittest.main()
