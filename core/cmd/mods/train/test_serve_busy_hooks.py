# 応答の開始と終了で on_busy・on_idle を呼ぶ位置の試験（U600）。偽の監視と偽の処理で、順序と例外時を確かめる。
import http.client
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import serve_main


class FakeModes:
    # {"責務":{"FakeModes":"on_busy・on_idle の呼び出しを共有の記録へ残す偽の監視"},"フィールド":{"log":"呼び出しの順序を残す一覧"},"副作用":{}}

    # {"責務":{"__init__":"記録の一覧を受け取る"},"引数":{"log":"呼び出しを足していく list"},"戻り値":"なし","エラー":"なし"}
    def __init__(self, log):
        self.log = log

    # {"責務":{"on_busy":"busy と記録する"},"引数":{},"戻り値":"なし","エラー":"なし"}
    def on_busy(self):
        self.log.append("busy")

    # {"責務":{"on_idle":"idle と記録する"},"引数":{},"戻り値":"なし","エラー":"なし"}
    def on_idle(self):
        self.log.append("idle")


# {"責務":{"make_base":"処理の前後を記録する偽の要求処理クラスを作る"},
#  "引数":{"log":"記録の一覧","fail":"True なら do_POST で例外を出す"},"戻り値":"BaseHTTPRequestHandler の派生クラス","エラー":"なし"}
def make_base(log, fail=False):
    class Base(BaseHTTPRequestHandler):
        # {"責務":{"do_POST":"handler と記録し、fail なら RuntimeError を出す。そうでなければ 200 を返す"},"引数":{},"戻り値":"なし","エラー":{"RuntimeError":"fail の時"}}
        def do_POST(self):
            log.append("handler")
            if fail:
                raise RuntimeError("boom")
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"ok")

        def log_message(self, *args):
            pass

    return Base


class ServeBusyHooksTest(unittest.TestCase):
    # {"責務":{"ServeBusyHooksTest":"応答の前に on_busy、後に on_idle が呼ばれることの試験"},"フィールド":{},"副作用":{"通信":"ループバックのみ"}}

    # {"責務":{"_post":"偽の処理を載せたサーバーへ POST し、状態を返す"},
    #  "引数":{"handler":"要求処理クラス"},"戻り値":"HTTP 状態（接続が切れた時は None）","副作用":{"通信":"ループバックのスレッド"},"エラー":"なし"}
    def _post(self, handler):
        server = HTTPServer(("127.0.0.1", 0), handler)
        th = threading.Thread(target=server.serve_forever, daemon=True)
        th.start()
        status = None
        try:
            conn = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=5)
            try:
                conn.request("POST", "/x", body=b"{}")
                status = conn.getresponse().status
            except (http.client.HTTPException, OSError):
                status = None  # 例外時は応答が返らず切れる
            finally:
                conn.close()
        finally:
            server.shutdown()
            server.server_close()
            th.join(5)
        return status

    # {"責務":{"test_order":"busy → handler → idle の順で呼ばれる"},"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_order(self):
        log = []
        handler = serve_main.with_resource_modes(make_base(log), FakeModes(log))
        self.assertEqual(self._post(handler), 200)
        self.assertEqual(log, ["busy", "handler", "idle"])

    # {"責務":{"test_idle_on_exception":"処理が例外でも idle が呼ばれ、busy は先に呼ばれる"},"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_idle_on_exception(self):
        log = []
        handler = serve_main.with_resource_modes(make_base(log, fail=True), FakeModes(log))
        self._post(handler)
        self.assertEqual(log, ["busy", "handler", "idle"])

    # {"責務":{"test_each_request":"要求ごとに busy と idle が対で呼ばれる"},"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_each_request(self):
        log = []
        handler = serve_main.with_resource_modes(make_base(log), FakeModes(log))
        self._post(handler)
        self._post(handler)
        self.assertEqual(log, ["busy", "handler", "idle"] * 2)

    # {"責務":{"test_no_modes_no_wrapper":"modes が無い時は派生を足さず、何も呼ばない"},"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_no_modes_no_wrapper(self):
        log = []
        base = make_base(log)
        self.assertEqual(self._post(base), 200)
        self.assertEqual(log, ["handler"])


if __name__ == "__main__":
    unittest.main()


# {"責務":{"ResourceSetEndpointTest":"POST /ops/resource_set が ResourceModes.update に渡り、誤りは 400 になることの試験（U712）"}}
class ResourceSetEndpointTest(unittest.TestCase):
    # {"責務":{"_call":"本文つきで /ops/resource_set を呼び、(状態, 辞書) を返す補助"},"引数":{"modes":"偽または実物の modes","raw":"本文のバイト列"},"戻り値":"(status, doc)"}
    def _call(self, modes, raw):
        import json
        log = []
        server = HTTPServer(("127.0.0.1", 0), serve_main.with_resource_modes(make_base(log), modes))
        th = threading.Thread(target=server.serve_forever, daemon=True)
        th.start()
        try:
            conn = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=5)
            conn.request("POST", "/ops/resource_set", body=raw)
            r = conn.getresponse()
            doc = json.loads(r.read().decode("utf-8"))
            conn.close()
            return r.status, doc, log
        finally:
            server.shutdown()
            server.server_close()
            th.join(5)

    # {"責務":{"test_update_reaches_modes":"変更が modes.update に渡り、応答の切り替え（busy・idle）は呼ばれない"}}
    def test_update_reaches_modes(self):
        import resource_modes
        from unittest import mock
        with mock.patch("os.setpriority"):
            modes = resource_modes.ResourceModes({})
            modes._set_threads = lambda n: n
            status, doc, log = self._call(modes, b'{"idle_threads": 3}')
        self.assertEqual(status, 200)
        self.assertEqual(doc["modes"]["idle_threads"], 3)
        self.assertEqual(modes.modes["idle_threads"], 3)
        self.assertEqual(log, [])

    # {"責務":{"test_bad_body_is_400":"値の誤り・辞書でない本文は 400 で、設定は変わらない"}}
    def test_bad_body_is_400(self):
        import resource_modes
        modes = resource_modes.ResourceModes({})
        for raw in (b'{"idle_threads": 0}', b'[1]', b'not json', b'{"x": 1}'):
            with self.subTest(raw=raw):
                status, doc, _ = self._call(modes, raw)
                self.assertEqual(status, 400)
                self.assertIn("error", doc)
        self.assertEqual(modes.modes["idle_threads"], resource_modes.DEFAULTS["idle_threads"])
