# OpenAI 互換の stream: true の試験（U2502）。
# 実サーバー（ngram の成果物）と偽のサーバーを、ループバックの一時ポートで立てる。
# {"責務":{"module":"stream: true の結合が stream: false の本文と一致すること、最後が [DONE] であること、不正な型は 400 のままであること、途中で切れた応答を incomplete で返すことを確かめる"},
#  "処理":["実サーバーで chat_full と openai_compat_generate の stream の有無を比べる","生の SSE の最後の行が [DONE] で一度だけであることを確かめる","stream が真偽値でない時は 400（配信）と ValueError（op）を確かめる","途中で切れた偽の応答は、ここまでの本文と incomplete を返すことを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ネットワーク":"ループバックの一時ポートだけ","ファイル":"一時フォルダ（ngram の成果物）"}}
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

import ngram
import openai_client as oc
import openai_compat
import serve_main

MODEL = "mymodel"


# {"責務":{"post_raw":"POST /v1/chat/completions を送り、状態と本文の文字列を返す（HTTP の誤りも状態で返す）"},
#  "引数":{"base":"接続先の URL","body":"送る JSON の辞書"},"戻り値":"(状態, 本文の文字列)","エラー":"なし"}
def post_raw(base, body):
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(base + "/v1/chat/completions", data=data, method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8")


# {"責務":{"data_lines":"SSE の本文から data: の後ろの文字列を順に取り出す"},
#  "引数":{"text":"SSE の本文"},"戻り値":"data: の後ろの文字列の一覧","エラー":"なし"}
def data_lines(text):
    return [ln[len("data: "):] for ln in text.split("\n") if ln.startswith("data: ")]


class ServedStreamTest(unittest.TestCase):
    # {"責務":{"ServedStreamTest":"実サーバーに対する stream: true の結合と終わり方を確かめる"},"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabcabc\n")
        cls.model_dir = os.path.join(cls.tmp.name, MODEL)
        ngram.ngram_train({"dataset": data, "out_dir": cls.model_dir, "order": 3})
        cls.srv = serve_main.build_server("ngram", cls.model_dir)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def test_joined_stream_matches_non_stream(self):
        # 本文の結合と終了の理由が、stream: false の本文と一致する（温度 0・seed 固定）
        client = oc.ChatClient(self.base)
        for max_tokens in (1, 8, 32):
            plain = client.chat_full(MODEL, "a", max_tokens, 0, stream=False)
            streamed = client.chat_full(MODEL, "a", max_tokens, 0, stream=True)
            self.assertEqual(streamed["text"], plain["text"], f"max_tokens={max_tokens}")
            self.assertEqual(streamed["finish_reason"], plain["finish_reason"])

    def test_raw_sse_ends_with_done_once(self):
        # 生の SSE は data: の行で、最後の行が [DONE] で一度だけ現れる
        status, text = post_raw(self.base, {"model": MODEL, "messages": [{"role": "user", "content": "a"}],
                                            "max_tokens": 6, "stream": True})
        self.assertEqual(status, 200)
        lines = data_lines(text)
        self.assertEqual(lines[-1], "[DONE]")
        self.assertEqual(lines.count("[DONE]"), 1)
        for raw in lines[:-1]:
            self.assertEqual(json.loads(raw)["object"], "chat.completion.chunk")

    def test_non_boolean_stream_is_400(self):
        # 真偽値でない stream は、配信では 400 のまま
        status, _ = post_raw(self.base, {"model": MODEL, "messages": [{"role": "user", "content": "a"}],
                                         "stream": "yes"})
        self.assertEqual(status, 400)

    def test_op_stream_matches_and_rejects_non_boolean(self):
        # op の openai_compat_generate も、stream の有無で本文が同じ。真偽値でなければ ValueError
        req = {"base_url": self.base, "model": MODEL, "prompt": "a", "max_tokens": 8, "seed": 0}
        plain = openai_compat.openai_compat_generate(dict(req, stream=False))
        streamed = openai_compat.openai_compat_generate(dict(req, stream=True))
        self.assertEqual(streamed["text"], plain["text"])
        self.assertEqual(streamed["finish_reason"], plain["finish_reason"])
        with self.assertRaises(ValueError):
            openai_compat.openai_compat_generate(dict(req, stream="yes"))


class CutStreamHandler(BaseHTTPRequestHandler):
    # {"責務":{"CutStreamHandler":"role と本文の二行を送り、[DONE] も終了の理由も送らずに接続を閉じる偽のサーバー"},
    #  "フィールド":{"protocol_version":"HTTP/1.0（本文の終わりは接続を閉じた時）"}}
    protocol_version = "HTTP/1.0"

    def do_POST(self):
        # {"責務":{"do_POST":"途中で切れた SSE を返す"},"処理":["要求の本文を読み捨てる","二行だけ送って閉じる"]}
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for content in ("", "a", "b"):
            delta = {"role": "assistant", "content": content} if content == "" else {"content": content}
            obj = {"choices": [{"index": 0, "delta": delta, "finish_reason": None}]}
            self.wfile.write(b"data: " + json.dumps(obj).encode("utf-8") + b"\n\n")
        self.wfile.flush()

    def log_message(self, *args):
        pass


class CutStreamTest(unittest.TestCase):
    # {"責務":{"CutStreamTest":"途中で切れた SSE は、ここまでの本文と incomplete で返ることを確かめる"},"引数":{},"戻り値":{},"副作用":{}}
    def test_cut_stream_returns_partial_text_as_incomplete(self):
        srv = HTTPServer(("127.0.0.1", 0), CutStreamHandler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            got = oc.ChatClient(base).chat_full(MODEL, "a", 8, 0, stream=True)
        finally:
            srv.shutdown()
            srv.server_close()
        self.assertEqual(got["text"], "ab")
        self.assertEqual(got["finish_reason"], "incomplete")


if __name__ == "__main__":
    unittest.main()
