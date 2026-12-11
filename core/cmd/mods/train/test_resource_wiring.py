# 資源の設定（U396）の学習・応答への接続（U450）の試験。
# {"責務":{"module":"応答の前後の on_busy・on_idle の呼び出し順序、学習中の poll_gpu による pause_file、設定が無い時に既存の動きが変わらないこと"}}
import http.client
import json
import os
import tempfile
import threading
import unittest
from unittest import mock

import ngram
import package
import resource_modes
import serve_main
import trainer
from test_resources import BASE


# {"責務":{"TrainWiringTest":"trainer の学習ループへの接続の試験"}}
class TrainWiringTest(unittest.TestCase):
    # {"責務":{"_data":"学習用の文章を書いて、パスを返す"},"引数":{"tmp":"一時フォルダ"},"戻り値":{"path":"文章のパス"}}
    def _data(self, tmp):
        data = os.path.join(tmp, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabcabd\n" * 60)
        return data

    # {"責務":{"test_gpu_busy_creates_pause_and_pauses":"他の作業が GPU を使うと印が立ち、既存の一時停止で保存して戻る"}}
    def test_gpu_busy_creates_pause_and_pauses(self):
        with tempfile.TemporaryDirectory() as tmp:
            mark = os.path.join(tmp, "pause")
            req = dict(BASE, dataset=self._data(tmp), out_dir=os.path.join(tmp, "out"), pause_file=mark,
                       resource_modes={"yield_when_gpu_busy": True})
            with mock.patch.object(resource_modes, "detect_gpu_busy", return_value=True), \
                    mock.patch.object(trainer, "GPU_POLL_EVERY", 1):
                r = trainer.OPS["train"](req)
            self.assertTrue(r["paused"])
            self.assertTrue(os.path.exists(mark))
            self.assertTrue(os.path.exists(os.path.join(tmp, "out", "checkpoint.pt")))

    # {"責務":{"test_gpu_idle_does_not_pause":"GPU が使われていなければ印を立てず完走する"}}
    def test_gpu_idle_does_not_pause(self):
        with tempfile.TemporaryDirectory() as tmp:
            mark = os.path.join(tmp, "pause")
            req = dict(BASE, dataset=self._data(tmp), out_dir=os.path.join(tmp, "out"), pause_file=mark,
                       resource_modes={"yield_when_gpu_busy": True})
            with mock.patch.object(resource_modes, "detect_gpu_busy", return_value=False), \
                    mock.patch.object(trainer, "GPU_POLL_EVERY", 1):
                r = trainer.OPS["train"](req)
            self.assertFalse(r["paused"])
            self.assertFalse(os.path.exists(mark))

    # {"責務":{"test_no_setting_never_polls":"resource_modes が無い時は検知を一度も呼ばず、結果も従来どおり"}}
    def test_no_setting_never_polls(self):
        with tempfile.TemporaryDirectory() as tmp:
            req = dict(BASE, dataset=self._data(tmp), out_dir=os.path.join(tmp, "out"))
            with mock.patch.object(resource_modes, "detect_gpu_busy") as det, \
                    mock.patch.object(trainer, "GPU_POLL_EVERY", 1):
                r = trainer.OPS["train"](req)
            det.assert_not_called()
            self.assertFalse(r["paused"])
            with open(os.path.join(tmp, "out", "config.json"), encoding="utf-8") as f:
                self.assertNotIn("resource_modes", json.load(f))

    # {"責務":{"test_bad_setting_rejected":"resource_modes の型・値の誤りを INVALID_INPUT として拒否する"}}
    def test_bad_setting_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            for bad in ("x", {"serve_mode": "fast"}):
                req = dict(BASE, dataset=self._data(tmp), out_dir=os.path.join(tmp, "out"), resource_modes=bad)
                with self.assertRaises(trainer.InputError):
                    trainer.OPS["train"](req)


# {"責務":{"ServeWiringTest":"serve_main の応答の前後への接続の試験"}}
class ServeWiringTest(unittest.TestCase):
    # {"責務":{"_serve":"package の配信を起こし、(サーバー, ポート, 一時フォルダ) を返す"},"引数":{"modes":"ResourceModes か None"},"戻り値":{"tuple":"サーバー・ポート・一時フォルダ"}}
    def _serve(self, modes):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        data = os.path.join(tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabc\n")
        model = os.path.join(tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
        pkg = os.path.join(tmp.name, "pkg")
        os.makedirs(pkg)
        package.package_build({"out_dir": pkg, "roles": {"conversation": model}})
        srv = serve_main.build_server("package", pkg, "127.0.0.1", 0, modes=modes)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return srv, srv.server_address[1]

    # {"責務":{"_post":"POST /package を送り、状態コードを返す"},"引数":{"port":"ポート"},"戻り値":{"status":"状態コード"}}
    def _post(self, port):
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        try:
            conn.request("POST", "/package", body=json.dumps({"text": "abc"}), headers={"Content-Type": "application/json"})
            resp = conn.getresponse()
            resp.read()
            return resp.status
        finally:
            conn.close()

    # {"責務":{"_wait_until":"条件が真になるまで短く待つ（応答後の後始末の完了を待つ）"},"引数":{"cond":"判定の関数"},"戻り値":"なし（時間切れでも例外にせず、続く判定に任せる）"}}
    def _wait_until(self, cond, limit=5.0):
        # 条件が真になるか、上限の秒数を過ぎるまで 10 ms ずつ待つ。
        import time
        end = time.monotonic() + limit
        while not cond() and time.monotonic() < end:
            time.sleep(0.01)

    # {"責務":{"test_busy_then_idle_order":"起動時に on_idle、応答ごとに on_busy → 応答 → on_idle の順で呼ぶ"}}
    def test_busy_then_idle_order(self):
        events = []
        modes = mock.Mock()
        modes.on_idle.side_effect = lambda: events.append("idle")
        modes.on_busy.side_effect = lambda: events.append("busy")
        srv, port = self._serve(modes)
        self.assertEqual(events, ["idle"])  # 起動時の待機の優先度
        self._post(port)
        # 応答を送った後に on_idle が走るため、上限付きで待ってから判定する。
        self._wait_until(lambda: len(events) == 3)
        self.assertEqual(events, ["idle", "busy", "idle"])

    # {"責務":{"test_idle_called_even_on_error":"要求が誤り（400 など）でも on_idle で待機へ戻る"}}
    def test_idle_called_even_on_error(self):
        modes = mock.Mock()
        srv, port = self._serve(modes)
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        conn.request("POST", "/nope", body=b"{}")
        conn.getresponse().read()
        conn.close()
        self.assertEqual(modes.on_busy.call_count, 1)
        # 応答を送った後に on_idle が走るため、上限付きで待ってから判定する。
        self._wait_until(lambda: modes.on_idle.call_count == 2)
        self.assertEqual(modes.on_idle.call_count, 2)  # 起動時 + 応答後

    # {"責務":{"test_no_modes_unchanged":"modes が無い時は派生クラスを足さない（既存と同じ処理クラス）"}}
    def test_no_modes_unchanged(self):
        srv, port = self._serve(None)
        self.assertNotIn("ModesHandler", [c.__name__ for c in srv.RequestHandlerClass.__mro__])
        self.assertEqual(self._post(port), 200)


if __name__ == "__main__":
    unittest.main()
