# 失敗の符号と対処文の試験（U542）
import http.client
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path

import idle_daemon
import learn_hints as lh
import ngram
import package
import serve_main


# {"責務":{"LearnHintsTest":"符号の分類と、対処文の表が全符号をそろえていることを確かめる"}}
class LearnHintsTest(unittest.TestCase):
    # {"責務":{"test_classify_table":"失敗の文字列と符号の対応を表で確かめる"}}
    def test_classify_table(self):
        cases = [
            ("RuntimeError: CUDA out of memory. Tried to allocate", False, lh.OUT_OF_MEMORY),
            ("MemoryError: ", False, lh.OUT_OF_MEMORY),
            ("OSError: [Errno 28] No space left on device", False, lh.DISK_FULL),
            ("ModuleNotFoundError: No module named 'torch'", False, lh.PYTHON_UNAVAILABLE),
            ("ModuleNotFoundError: No module named 'numpy'", False, lh.TRAIN_FAILED),
            ("RuntimeError: nan loss", False, lh.TRAIN_FAILED),
            ("steps が不正です", True, lh.INVALID_INPUT),
            ("out of memory", True, lh.INVALID_INPUT),  # 入力の誤りが先
            (None, False, lh.TRAIN_FAILED),
        ]
        for msg, is_in, code in cases:
            with self.subTest(msg=msg):
                self.assertEqual(lh.classify(msg, is_in), code)

    # {"責務":{"test_every_code_has_hint":"全符号に空でない日本語の対処文があり、メモリ不足は小さい用途と退避、容量不足は退避先に触れる"}}
    def test_every_code_has_hint(self):
        for code in (lh.INVALID_INPUT, lh.PYTHON_UNAVAILABLE, lh.OUT_OF_MEMORY, lh.DISK_FULL, lh.TRAIN_FAILED):
            hint = lh.hint_for(code)
            self.assertTrue(hint.strip())
            self.assertLessEqual(hint.count("。"), 2, code)
        self.assertIn("小さい", lh.hint_for(lh.OUT_OF_MEMORY))
        self.assertIn("退避", lh.hint_for(lh.OUT_OF_MEMORY))
        self.assertIn("退避先", lh.hint_for(lh.DISK_FULL))
        self.assertEqual(lh.hint_for("UNKNOWN"), lh.hint_for(lh.TRAIN_FAILED))

    # {"責務":{"test_error_fields":"応答に足す code と hint の組を確かめる"}}
    def test_error_fields(self):
        f = lh.error_fields("No space left on device")
        self.assertEqual(f, {"code": "DISK_FULL", "hint": lh.HINTS["DISK_FULL"]})


# {"責務":{"LearnEndpointTest":"POST /ops/idle_start・idle_stop（U541）と、失敗の応答の code・hint（U542）を配信越しに確かめる"},
#  "副作用":{"通信":"ループバックのポートを開く","スレッド":"idle_start で常駐を作り、後始末で止めて元の常駐へ戻す"}}
class LearnEndpointTest(unittest.TestCase):
    # {"責務":{"setUpClass":"package の配信を一度だけ起こす"}}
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
        cls.srv = serve_main.build_server("package", pkg, "127.0.0.1", 0)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.saved = idle_daemon.get_monitor()

    # {"責務":{"tearDownClass":"配信を止め、常駐を元に戻す"}}
    @classmethod
    def tearDownClass(cls):
        idle_daemon.set_monitor(cls.saved)
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    # {"責務":{"post":"POST を送り、（状態, JSON の辞書）を返す"},"引数":{"path":"パス","body":"バイト列"}}
    def post(self, path, body=b"{}"):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        conn.request("POST", path, body=body, headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        raw = resp.read()
        conn.close()
        return resp.status, json.loads(raw) if raw else {}

    # {"責務":{"test_idle_start_stop":"既定は停止、idle_start で動き、idle_stop で止まる。値の誤りは 400"}}
    def test_idle_start_stop(self):
        idle_daemon.set_monitor(idle_daemon.IdleMonitor())
        self.assertFalse(idle_daemon.status()["running"])
        status, doc = self.post("/ops/idle_start", b'{"interval_seconds": 5, "os_readers": false}')
        self.assertEqual(status, 200)
        self.assertTrue(doc["running"])
        self.assertEqual(doc["interval_seconds"], 5.0)
        status, doc = self.post("/ops/idle_stop")
        self.assertEqual((status, doc["running"]), (200, False))
        self.assertEqual(self.post("/ops/idle_start", b'{"interval_seconds": 0.1}')[0], 400)
        self.assertEqual(self.post("/ops/idle_start", b'{"idle_cpu_threshold_percent": -1}')[0], 400)
        self.assertEqual(self.post("/ops/idle_start", b"[1]")[0], 400)
        self.assertFalse(idle_daemon.status()["running"])

    # {"責務":{"test_error_has_code_and_hint":"入力の誤り（400）に code と hint が付き、許可済みの追加 op が呼べる"}}
    def test_error_has_code_and_hint(self):
        status, doc = self.post("/ops/train", b'{"dataset": "", "out_dir": ""}')
        self.assertEqual(status, 400)
        self.assertEqual(doc["code"], "INVALID_INPUT")
        self.assertEqual(doc["hint"], lh.HINTS["INVALID_INPUT"])
        status, doc = self.post("/ops/preset_list")
        self.assertEqual(status, 200)
        self.assertTrue(doc["result"]["presets"])
        status, doc = self.post("/ops/profile_defaults", b'{"intent": "none"}')
        self.assertEqual(status, 200)
        self.assertIn(doc["result"]["type"], "ABCDEFGHI")


if __name__ == "__main__":
    unittest.main()
