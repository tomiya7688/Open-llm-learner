# OpenAI 互換の usage・finish_reason・停止語・SSE（stream=true）の試験（U473）。
# 偽のサーバーはループバックの一時ポートで立てる。ループバック以外の接続先は通信の前に拒否されることも確かめる。
# {"責務":{"module":"chat_full と openai_compat_generate の応答の読取りを、偽のサーバーで確かめる"},
#  "処理":["usage と finish_reason を読む","停止語を送り、応答に含めない","SSE を逐次読み、途中で切れた応答を incomplete にする","入力の誤りとループバック以外を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ネットワーク":"ループバックの一時ポートだけ"}}
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import openai_client as oc
import openai_compat


class FakeRuntime(BaseHTTPRequestHandler):
    # {"責務":{"FakeRuntime":"設定された応答を返す偽の OpenAI 互換サーバー。受け取った要求の本文を記録する"},
    #  "フィールド":{"reply":"非ストリーミングの応答（辞書）","sse":"SSE の各行（bytes の列）。None なら reply を返す",
    #               "sse_close_early":"true なら SSE を途中で閉じる","last_body":"最後に受け取った要求の辞書"}}
    reply = {}
    sse = None
    sse_close_early = False
    last_body = None

    def do_POST(self):
        # {"責務":{"do_POST":"要求の本文を記録し、設定された応答を返す"},"処理":["本文を読んで記録する","sse が無ければ JSON を返す","sse があれば行を順に返す"]}
        length = int(self.headers.get("Content-Length", 0))
        FakeRuntime.last_body = json.loads(self.rfile.read(length).decode("utf-8"))
        if self.sse is None:
            body = json.dumps(self.reply).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for line in self.sse:
            self.wfile.write(line)
        self.wfile.flush()

    def log_message(self, *args):
        pass


def chunk(content=None, finish=None, usage=None):
    # {"責務":{"chunk":"SSE の一行（data: の JSON）を作る"},"引数":{"content":"delta の本文","finish":"finish_reason","usage":"usage"},"戻り値":{"line":"bytes"}}
    obj = {"choices": [{"delta": {} if content is None else {"content": content}, "finish_reason": finish}]}
    if usage is not None:
        obj["usage"] = usage
    return b"data: " + json.dumps(obj).encode("utf-8") + b"\n\n"


def serve():
    # {"責務":{"serve":"ループバックの一時ポートで偽のサーバーを立て、サーバーと接続先の URL を返す"},"戻り値":{"srv":"サーバー","url":"接続先"}}
    srv = HTTPServer(("127.0.0.1", 0), FakeRuntime)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


class UsageAndFinishTest(unittest.TestCase):
    # {"責務":{"UsageAndFinishTest":"非ストリーミングの usage・finish_reason・停止語を確かめる"}}

    def setUp(self):
        FakeRuntime.sse = None
        FakeRuntime.last_body = None
        FakeRuntime.reply = {"choices": [{"message": {"content": "hello"}, "finish_reason": "stop"}],
                             "usage": {"prompt_tokens": 7, "completion_tokens": 2}}
        self.srv, self.url = serve()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    def test_usage_and_finish_reason_are_read(self):
        # usage の二つの数と finish_reason を結果に含める
        got = oc.ChatClient(self.url).chat_full("m", "hi")
        self.assertEqual(got, {"text": "hello", "finish_reason": "stop",
                               "usage": {"prompt_tokens": 7, "completion_tokens": 2}})

    def test_length_finish_reason_is_kept(self):
        # サーバーが length と返せば、そのまま返す（停止語で止まった訳ではない）
        FakeRuntime.reply["choices"][0]["finish_reason"] = "length"
        self.assertEqual(oc.ChatClient(self.url).chat_full("m", "hi")["finish_reason"], "length")

    def test_missing_finish_reason_is_incomplete(self):
        # finish_reason が無い応答は、途中で切れたものとして incomplete にする
        FakeRuntime.reply["choices"][0].pop("finish_reason")
        self.assertEqual(oc.ChatClient(self.url).chat_full("m", "hi")["finish_reason"], "incomplete")

    def test_missing_usage_is_none(self):
        # usage が無い・形が違う時は None にし、本文は失わない
        FakeRuntime.reply.pop("usage")
        got = oc.ChatClient(self.url).chat_full("m", "hi")
        self.assertEqual(got["usage"], {"prompt_tokens": None, "completion_tokens": None})
        FakeRuntime.reply["usage"] = {"prompt_tokens": True, "completion_tokens": -1}
        self.assertEqual(oc.ChatClient(self.url).chat_full("m", "hi")["usage"],
                         {"prompt_tokens": None, "completion_tokens": None})

    def test_stop_is_sent_by_default_and_is_removed_from_reply(self):
        # 既定の停止語を送る。サーバーが停止語を本文に含めても、停止語より前だけを返す
        FakeRuntime.reply = {"choices": [{"message": {"content": "hello\n\nlater"}, "finish_reason": "length"}]}
        got = oc.ChatClient(self.url).chat_full("m", "hi")
        self.assertEqual(FakeRuntime.last_body["stop"], ["\n\n"])
        self.assertEqual(got["text"], "hello")
        self.assertEqual(got["finish_reason"], "stop")

    def test_custom_stop_list_is_sent_and_earliest_match_wins(self):
        # 利用者の停止語を送り、複数の停止語が現れたら最も前の位置で切る
        FakeRuntime.reply = {"choices": [{"message": {"content": "ab。cd\n"}, "finish_reason": "stop"}]}
        got = oc.ChatClient(self.url).chat_full("m", "hi", stop=["\n", "。"])
        self.assertEqual(FakeRuntime.last_body["stop"], ["\n", "。"])
        self.assertEqual(got["text"], "ab")

    def test_stop_validation_rejects_bad_lists(self):
        # 件数・型・空・長さの誤りは送る前に ValueError
        bads = [[], ["a", "b", "c", "d", "e"], [""], [3], "x", ["x" * 65]]
        for bad in bads:
            with self.subTest(stop=bad), self.assertRaises(ValueError):
                oc.ChatClient(self.url).chat_full("m", "hi", stop=bad)
        self.assertIsNone(FakeRuntime.last_body)  # 送られていない

    def test_op_returns_finish_reason_and_usage(self):
        # op の戻り値に finish_reason と usage を含める
        got = openai_compat.openai_compat_generate({"base_url": self.url, "model": "m", "prompt": "hi"})
        self.assertEqual(got["finish_reason"], "stop")
        self.assertEqual(got["usage"], {"prompt_tokens": 7, "completion_tokens": 2})
        self.assertEqual(got["text"], "hello")

    def test_op_rejects_non_bool_stream(self):
        # stream は真偽値だけ許す
        with self.assertRaises(ValueError):
            openai_compat.openai_compat_generate({"base_url": self.url, "model": "m", "prompt": "hi", "stream": "yes"})


class StreamTest(unittest.TestCase):
    # {"責務":{"StreamTest":"SSE（stream=true）の逐次読込みと、途中で切れた応答の扱いを確かめる"}}

    def setUp(self):
        FakeRuntime.reply = {}
        FakeRuntime.sse = None
        FakeRuntime.last_body = None
        self.srv, self.url = serve()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    def test_sse_chunks_are_joined_with_usage_and_finish(self):
        # 行を順に連結し、最後の usage と finish_reason を採る。[DONE] で止まる
        FakeRuntime.sse = [chunk("he"), chunk("llo", "stop", {"prompt_tokens": 3, "completion_tokens": 2}),
                           b"data: [DONE]\n\n"]
        got = oc.ChatClient(self.url).chat_full("m", "hi", stream=True)
        self.assertTrue(FakeRuntime.last_body["stream"])
        self.assertEqual(got, {"text": "hello", "finish_reason": "stop",
                               "usage": {"prompt_tokens": 3, "completion_tokens": 2}})

    def test_stop_inside_stream_is_removed(self):
        # SSE でも停止語は本文に含めない
        FakeRuntime.sse = [chunk("ab"), chunk("\n\nzz", "stop"), b"data: [DONE]\n\n"]
        got = oc.ChatClient(self.url).chat_full("m", "hi", stream=True)
        self.assertEqual(got["text"], "ab")
        self.assertEqual(got["finish_reason"], "stop")

    def test_cut_stream_is_incomplete_and_keeps_partial_text(self):
        # finish_reason が来る前に接続が切れた応答は、ここまでの本文と incomplete を返す（例外にしない）
        FakeRuntime.sse = [chunk("he"), chunk("ll")]
        got = oc.ChatClient(self.url).chat_full("m", "hi", stream=True)
        self.assertEqual(got["text"], "hell")
        self.assertEqual(got["finish_reason"], "incomplete")
        self.assertEqual(got["usage"], {"prompt_tokens": None, "completion_tokens": None})

    def test_done_without_finish_reason_is_incomplete(self):
        # [DONE] が来ても、終了の理由が無ければ完了とはみなさない
        FakeRuntime.sse = [chunk("ok"), b"data: [DONE]\n\n"]
        self.assertEqual(oc.ChatClient(self.url).chat_full("m", "hi", stream=True)["finish_reason"], "incomplete")

    def test_broken_json_line_is_a_fault(self):
        # SSE の一行が JSON でなければ応答の誤り
        FakeRuntime.sse = [b"data: {not json\n\n"]
        with self.assertRaises(oc.RuntimeFault):
            oc.ChatClient(self.url).chat_full("m", "hi", stream=True)

    def test_error_line_is_a_fault(self):
        # サーバーが error を SSE で返したら応答の誤り
        FakeRuntime.sse = [b'data: {"error": {"message": "x"}}\n\n']
        with self.assertRaises(oc.RuntimeFault):
            oc.ChatClient(self.url).chat_full("m", "hi", stream=True)

    def test_op_stream_option_reaches_the_server(self):
        # op の stream=true が SSE の要求として届き、結果に finish_reason を含める
        FakeRuntime.sse = [chunk("x", "length"), b"data: [DONE]\n\n"]
        got = openai_compat.openai_compat_generate({"base_url": self.url, "model": "m", "prompt": "hi", "stream": True})
        self.assertTrue(FakeRuntime.last_body["stream"])
        self.assertEqual(got["finish_reason"], "length")


class LoopbackOnlyTest(unittest.TestCase):
    # {"責務":{"LoopbackOnlyTest":"ループバック以外の接続先は、通信の前に ValueError で拒否されることを確かめる"}}

    def test_non_loopback_is_refused_before_any_connection(self):
        # 外部の接続先と https は、要求を作る前に拒否する（通信は起きない）
        for bad in ["http://10.0.0.1:8080", "https://127.0.0.1:8080", "http://example.invalid"]:
            with self.subTest(base_url=bad), self.assertRaises(ValueError):
                openai_compat.openai_compat_generate({"base_url": bad, "model": "m", "prompt": "hi", "stream": True})


if __name__ == "__main__":
    unittest.main()
