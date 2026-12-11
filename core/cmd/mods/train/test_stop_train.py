#!/usr/bin/env python3
# 学習の中断の試験（U482）。停止要求で学習が途中で止まり、チェックポイントから再開した結果が一括学習と一致することを確かめる。
# {"責務":{"StopTrainTest":"停止要求の受け取り（trainer と POST /ops/stop）と、停止後の再開の一致を確かめる"},
#  "処理":["progress の通知の中で停止を要求し、同じ学習を途中で止める","止めた学習を resume で完走させ、一括学習の重みと比べる","実行中でない学習への停止は無視され、次の学習へ持ち越されないことを確かめる","/ops/stop の入口（認証・本文の検査・実行中の学習への印）を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く","通信":"ループバックのポートを開く"}}
import http.client
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ngram  # noqa: E402
import package  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw", "log_every": 1}


class StopTrainTest(unittest.TestCase):
    # {"責務":{"StopTrainTest":"停止要求と再開の試験"},"処理":["各試験を一時フォルダで行う"],"引数":[],"戻り値":[],"副作用":{}}

    # {"責務":{"_train"},"処理":["指定の設定で学習する","stop_at があれば、その step の progress で停止を要求する"],
    #  "引数":{"root":"フォルダ","name":"成果物の名前","stop_at":"停止を要求する step（None は要求しない）","extra":"上書きする設定"},"戻り値":"（結果, 成果物のパス）"}
    def _train(self, root, name, stop_at=None, **extra):
        out = os.path.join(root, name)
        req = dict(BASE, dataset=os.path.join(root, "data.txt"), out_dir=out, **extra)
        orig = trainer.emit

        def hook(ev, data):
            orig(ev, data)
            if ev == "progress" and stop_at is not None and data["step"] == stop_at:
                self.assertTrue(trainer.request_stop(out))  # 実行中の学習なので受け付けられる

        trainer.emit = hook
        try:
            return trainer.train(req), out
        finally:
            trainer.emit = orig

    def test_stop_then_resume_matches_fresh_run(self):
        # step 3 で停止し、resume で step 6 まで続けた重みは、一括の学習と一致する
        with tempfile.TemporaryDirectory() as root:
            Path(root, "data.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            _, fresh = self._train(root, "fresh", steps=6)
            res, out = self._train(root, "stopped", stop_at=3, steps=6)
            self.assertTrue(res["stopped"])
            self.assertEqual(res["stopped_at_step"], 3)
            self.assertTrue(os.path.exists(res["checkpoint"]))
            self.assertFalse(os.path.exists(os.path.join(out, "model.pt")))  # 完走していないので成果物は無い
            res2, resumed = self._train(root, "stopped", steps=6, resume=True)
            self.assertNotIn("stopped", res2)
            a = torch.load(os.path.join(fresh, "model.pt"), weights_only=False)
            b = torch.load(os.path.join(resumed, "model.pt"), weights_only=False)
            self.assertEqual(a.keys(), b.keys())
            for k in a:
                self.assertTrue(torch.allclose(a[k].float(), b[k].float(), atol=1e-6), k)

    def test_stop_without_running_train_is_ignored_and_not_carried_over(self):
        # 実行中でない out_dir への停止は受け付けず、その後の学習は止まらない
        with tempfile.TemporaryDirectory() as root:
            Path(root, "data.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            self.assertFalse(trainer.request_stop(os.path.join(root, "run")))
            res, _ = self._train(root, "run", steps=4)
            self.assertNotIn("stopped", res)
            self.assertEqual(trainer.ACTIVE_RUNS, {})  # 終わったら登録が残らない

    def test_registration_is_cleared_after_failure(self):
        # 入力の誤りで失敗しても、実行中の登録は残らない
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(trainer.InputError):
                trainer.train(dict(BASE, dataset=os.path.join(root, "none.txt"), out_dir=os.path.join(root, "x"), steps=0))
            self.assertEqual(trainer.ACTIVE_RUNS, {})


class StopEndpointTest(unittest.TestCase):
    # {"責務":{"StopEndpointTest":"POST /ops/stop の入口の試験"},"処理":["クラスで一度だけサーバーを起こす"],"引数":[],"戻り値":[],"副作用":{}}

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        Path(data).write_text("abcabc\n", encoding="utf-8")
        model = os.path.join(cls.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
        pkg = os.path.join(cls.tmp.name, "pkg")
        os.makedirs(pkg)
        package.package_build({"out_dir": pkg, "roles": {"conversation": model}})
        cls.pkg = pkg
        cls.token = "t" * 16
        cls.srv = serve_main.build_server("package", pkg, "127.0.0.1", 0, token=cls.token)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    # {"責務":{"post"},"引数":{"path":"パス","body":"バイト列","auth":"Bearer を付けるか"},"戻り値":"（状態, JSON の辞書）"}
    def post(self, path, body, auth=True):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        headers = {"Content-Type": "application/json"}
        if auth:
            headers["Authorization"] = "Bearer " + self.token
        conn.request("POST", path, body=body, headers=headers)
        resp = conn.getresponse()
        raw = resp.read()
        conn.close()
        return resp.status, json.loads(raw) if raw else {}

    def test_stop_needs_token_and_valid_body(self):
        self.assertEqual(self.post("/ops/stop", b"{}", auth=False)[0], 401)
        self.assertEqual(self.post("/ops/stop", b"{}")[0], 400)
        self.assertEqual(self.post("/ops/stop", b'{"out_dir": 3}')[0], 400)
        self.assertEqual(self.post("/ops/stop", b"[1]")[0], 400)

    def test_stop_sets_flag_only_for_running_train(self):
        key = trainer.stop_key("/tmp/oll-stop-test-run")
        self.assertEqual(self.post("/ops/stop", json.dumps({"out_dir": key}).encode()), (200, {"accepted": False}))
        ev = threading.Event()
        trainer.ACTIVE_RUNS[key] = ev  # 実行中の学習を模す
        try:
            self.assertEqual(self.post("/ops/stop", json.dumps({"out_dir": key}).encode()), (200, {"accepted": True}))
            self.assertTrue(ev.is_set())
            other = json.dumps({"out_dir": "/tmp/oll-stop-other"}).encode()
            self.assertEqual(self.post("/ops/stop", other), (200, {"accepted": False}))  # 別の学習には効かない
        finally:
            trainer.ACTIVE_RUNS.pop(key, None)

    def test_package_describe_reports_size(self):
        status, doc = self.post("/ops/package_describe", json.dumps({"package_dir": self.pkg}).encode())
        self.assertEqual(status, 200)
        self.assertIn("conversation", doc["result"]["roles"])
        self.assertGreater(doc["result"]["size_bytes"], 0)
        self.assertIn("text", doc["result"]["kinds"])


if __name__ == "__main__":
    unittest.main()
