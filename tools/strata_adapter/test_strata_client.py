"""strata_client の試験。Strataを使わず、ローカルの模擬サーバーで接続部分を確かめる。

実行: python3 -m unittest discover -s tools/strata_adapter -v
"""

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from strata_client import ContextTooLong, StrataClient, StrataError, StrataUnavailable, endpoint_warnings


class _FakeStrata(BaseHTTPRequestHandler):
    """Strataの応答を模した模擬サーバー。試験ごとに振る舞いを変えられる。"""

    # {"責務":{"do_GET":"健康確認とモデル一覧の模擬応答を返す"},
    #  "処理":["/health と /v1/models を判定する","それ以外は404を返す"],
    #  "引数":{},"戻り値":{}}
    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "ok", "max_context": 4096})
        elif self.path == "/v1/models":
            self._send(200, {"data": [{"id": "strata"}]})
        else:
            self._send(404, {"error": "not found"})

    # {"責務":{"do_POST":"チャットの模擬応答を返す。失敗を指示された時は500を返す"},
    #  "処理":["要求の本文を読む","fail指示があれば500を返す","正常時は最初の候補の本文を返す"],
    #  "引数":{},"戻り値":{}}
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        self.server.last_request = {"path": self.path, "body": body, "auth": self.headers.get("Authorization")}
        if self.path == "/v1/messages/count_tokens":
            content = body["messages"][0].get("content")
            if content == "nocount":  # 古いStrataを模す：数えるAPIが無い
                self._send(404, {"error": "not found"})
            elif content == "long":  # コンテキストの上限を超える入力
                self._send(200, {"input_tokens": 5000})
            else:
                self._send(200, {"input_tokens": 10})
            return
        self.server.chat_count = getattr(self.server, "chat_count", 0) + 1
        if body.get("messages") and body["messages"][0].get("content") == "fail":
            self._send(500, {"error": "boom"})
            return
        if body.get("messages") and body["messages"][0].get("content") == "broken":
            self._send(200, {"unexpected": True})
            return
        if body.get("messages") and body["messages"][0].get("content") == "empty":
            # 推論モデルが思考に上限を使い切った時の模擬（本文が空）
            self._send(200, {"choices": [{"message": {"role": "assistant", "content": ""}}]})
            return
        self._send(200, {"choices": [{"message": {"role": "assistant", "content": "こんにちは"}}]})

    # {"責務":{"_send":"JSONの応答を書き出す"},
    #  "処理":["状態とヘッダーを書く","本文をUTF-8で書く"],
    #  "引数":{"status":"HTTP状態","payload":"辞書"},"戻り値":{}}
    def _send(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    # {"責務":{"log_message":"試験中の標準出力を抑える"},"処理":["何もしない"],"引数":{"format":"書式","args":"値"},"戻り値":{}}
    def log_message(self, format, *args):
        return


class StrataClientTest(unittest.TestCase):
    """導入機の通信部分の試験。"""

    # {"責務":{"setUpClass":"模擬サーバーを起動する"},"処理":["空きポートで起動する","別スレッドで待ち受ける"],
    #  "引数":{"cls":"試験クラス"},"戻り値":{}}
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _FakeStrata)
        cls.server.last_request = None
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    # {"責務":{"tearDownClass":"模擬サーバーを止める"},"処理":["停止して閉じる"],"引数":{"cls":"試験クラス"},"戻り値":{}}
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    # {"責務":{"test_health_and_models":"健康確認とモデル一覧を取得できることを確かめる"},
    #  "処理":["healthを呼ぶ","list_modelsを呼ぶ","戻り値を確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_health_and_models(self):
        client = StrataClient(self.url)
        self.assertEqual(client.health(), {"status": "ok", "max_context": 4096})
        self.assertEqual(client.list_models(), [{"id": "strata"}])

    # {"責務":{"test_chat_returns_text":"チャットの本文を取り出せることを確かめる"},
    #  "処理":["chatを呼ぶ","本文と送った要求の形を確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_chat_returns_text(self):
        client = StrataClient(self.url)
        text = client.chat([{"role": "user", "content": "hi"}], max_tokens=16)
        self.assertEqual(text, "こんにちは")
        req = self.server.last_request
        self.assertEqual(req["path"], "/v1/chat/completions")
        self.assertEqual(req["body"]["max_tokens"], 16)

    # {"責務":{"test_context_overflow_is_refused_before_sending":"上限を超える入力は、Strataへ送る前に拒否されることを確かめる"},
    #  "処理":["上限を超える入力でchatを呼ぶ","ContextTooLongが出ることを確かめる","生成要求が送られていないことを確かめる"],
    #  "引数":{"self":"試験"},"戻り値":{}}
    def test_context_overflow_is_refused_before_sending(self):
        client = StrataClient(self.url)
        before = getattr(self.server, "chat_count", 0)
        with self.assertRaises(ContextTooLong) as cm:
            client.chat([{"role": "user", "content": "long"}], max_tokens=100)
        self.assertEqual(cm.exception.input_tokens, 5000)
        self.assertEqual(getattr(self.server, "chat_count", 0), before, "上限超過の要求が送られてしまいました")

    # {"責務":{"test_within_limit_is_sent":"上限内の入力は送られることを確かめる"},
    #  "処理":["上限内の入力でchatを呼ぶ","本文が返ることを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_within_limit_is_sent(self):
        client = StrataClient(self.url)
        self.assertEqual(client.chat([{"role": "user", "content": "hi"}], max_tokens=100), "こんにちは")

    # {"責務":{"test_old_strata_without_count_is_allowed":"数えるAPIが無い古いStrataでは、確認を飛ばして送れることを確かめる"},
    #  "処理":["数えるAPIが404のままchatを呼ぶ","本文が返ることを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_old_strata_without_count_is_allowed(self):
        client = StrataClient(self.url)
        self.assertEqual(client.chat([{"role": "user", "content": "nocount"}], max_tokens=100), "こんにちは")

    # {"責務":{"test_api_key_is_sent_as_bearer":"APIキーが認証ヘッダーとして送られることを確かめる"},
    #  "処理":["APIキー付きでchatを呼ぶ","送られたヘッダーを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_api_key_is_sent_as_bearer(self):
        client = StrataClient(self.url, api_key="secret-x")
        client.chat([{"role": "user", "content": "hi"}])
        self.assertEqual(self.server.last_request["auth"], "Bearer secret-x")

    # {"責務":{"test_unavailable_when_not_running":"Strataが起動していない時に導入機の例外になることを確かめる"},
    #  "処理":["閉じたポートへ接続する","StrataUnavailableが出ることを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_unavailable_when_not_running(self):
        probe = ThreadingHTTPServer(("127.0.0.1", 0), _FakeStrata)
        port = probe.server_address[1]
        probe.server_close()
        client = StrataClient(f"http://127.0.0.1:{port}", timeout=2)
        with self.assertRaises(StrataUnavailable):
            client.health()

    # {"責務":{"test_http_error_becomes_strata_error":"HTTPの誤りが導入機の例外になることを確かめる"},
    #  "処理":["failを指示してchatを呼ぶ","StrataErrorの状態が500であることを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_http_error_becomes_strata_error(self):
        client = StrataClient(self.url)
        with self.assertRaises(StrataError) as ctx:
            client.chat([{"role": "user", "content": "fail"}])
        self.assertEqual(ctx.exception.status, 500)

    # {"責務":{"test_unexpected_shape_becomes_strata_error":"応答の形式が違う時に導入機の例外になることを確かめる"},
    #  "処理":["brokenを指示してchatを呼ぶ","StrataErrorが出ることを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_unexpected_shape_becomes_strata_error(self):
        client = StrataClient(self.url)
        with self.assertRaises(StrataError):
            client.chat([{"role": "user", "content": "broken"}])

    # {"責務":{"test_endpoint_warnings":"外部の接続先で警告が出て、ループバックでは出ないことを確かめる"},
    #  "処理":["ループバックの接続先を確かめる","外部の接続先で警告が1件出ることを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_chat_holds_the_lock_while_requesting(self):
        # 同時実行は1件: 送信の間はロックが保持されている
        client = StrataClient("http://127.0.0.1:1")
        held = []

        def fake_request(method, path, payload=None):
            held.append(client._lock.locked())
            return {"choices": [{"message": {"content": "ok"}}]}

        client._request = fake_request
        client.check_context = lambda messages, max_tokens: None
        self.assertEqual(client.chat([{"role": "user", "content": "hi"}]), "ok")
        self.assertEqual(held, [True])

    def test_capabilities_match_design(self):
        # 能力の一覧は、設計書の表（名前・接続先）と一致する
        from strata_client import capabilities
        got = {(c["name"], c["method"], c["path"]) for c in capabilities()}
        self.assertEqual(got, {("model.text.generate", "POST", "/v1/chat/completions"),
                               ("runtime.health", "GET", "/health"),
                               ("runtime.models", "GET", "/v1/models")})

    def test_endpoint_warnings(self):
        self.assertEqual(endpoint_warnings("http://127.0.0.1:8080"), [])
        self.assertEqual(endpoint_warnings("http://localhost:8080"), [])
        self.assertEqual(len(endpoint_warnings("http://192.168.1.20:8080")), 1)


if __name__ == "__main__":
    unittest.main()
