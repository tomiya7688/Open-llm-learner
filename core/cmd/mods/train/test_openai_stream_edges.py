# OpenAI 互換の配信口の stream の端の試験（U964）。stream を省いた時の既定の応答（従来と同じ chat.completion）と、stream: true の SSE の終わりの行を確かめる。
# {"責務":{"module":"stream の既定の値（省略・false は非ストリーム）と、SSE の終わりの行（finish_reason の行・[DONE]）を固定する試験"},
#  "処理":["ngram の成果物を一時フォルダに作り、トークン付きの配信を立てる","stream を省いた時は application/json と chat.completion、data: 行は無い","stream: true の本文は text/event-stream で、最後の data: 行が [DONE]、その前が finish_reason の行","sse_lines の最後のバイト列は data: [DONE] と空行だけ（[DONE] は一度だけ）"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダとループバックのポートを使う"}
import json
import os
import tempfile
import threading
import unittest
import urllib.request

import ngram
import serve_main
import serve_openai

TOKEN = "e" * 32
MSG = [{"role": "user", "content": "a"}]


class OpenAIStreamEdgesTest(unittest.TestCase):
    # {"責務":{"OpenAIStreamEdgesTest":"stream の既定の値と SSE の終わりの行の試験"},"引数":{},"戻り値":{},"副作用":{}}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabcabc\n")
        cls.model = os.path.join(cls.tmp.name, "mymodel")
        ngram.ngram_train({"dataset": data, "out_dir": cls.model, "order": 3})
        cls.srv = serve_main.build_server("ngram", cls.model, token=TOKEN)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    # {"責務":{"post":"POST /v1/chat/completions を送り、状態・Content-Type・本文の文字列を返す"},
    #  "引数":{"body":"送る JSON の辞書"},"戻り値":"(状態, Content-Type, 本文の文字列)","エラー":"HTTP の誤りは例外にせず状態で返す"}
    def post(self, body):
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(self.base + "/v1/chat/completions", data=data, method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOKEN})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, resp.headers.get("Content-Type", ""), resp.read().decode("utf-8")

    # {"責務":{"base_body":"試験の基の要求（stream を含まない）を作る"},"戻り値":{"body":"model・messages・max_tokens を持つ辞書"}}
    @staticmethod
    def base_body():
        return {"model": "mymodel", "messages": MSG, "max_tokens": 4}

    # {"責務":{"test_omitted_stream_is_plain_json":"stream を省いた時は application/json の chat.completion で、SSE の行は無い（従来の応答）"}}
    def test_omitted_stream_is_plain_json(self):
        status, ctype, text = self.post(self.base_body())
        self.assertEqual(status, 200)
        self.assertIn("application/json", ctype)
        doc = json.loads(text)
        self.assertEqual(doc["object"], "chat.completion")
        self.assertEqual(doc["choices"][0]["message"]["role"], "assistant")
        self.assertIn(doc["choices"][0]["finish_reason"], ("stop", "length"))
        self.assertNotIn("data: ", text)

    # {"責務":{"test_stream_false_equals_omitted_shape":"stream: false は省いた時と同じ JSON の形（object と choices の鍵が同じ）"}}
    def test_stream_false_equals_omitted_shape(self):
        _, _, omitted = self.post(self.base_body())
        _, ctype, explicit = self.post(dict(self.base_body(), stream=False))
        self.assertIn("application/json", ctype)
        a, b = json.loads(omitted), json.loads(explicit)
        self.assertEqual(sorted(a), sorted(b))
        self.assertEqual(a["object"], b["object"])
        self.assertEqual(sorted(a["choices"][0]), sorted(b["choices"][0]))

    # {"責務":{"test_stream_true_ends_with_finish_then_done":"stream: true の本文は text/event-stream。最後の data 行は [DONE]、その前は finish_reason を持つ chunk（content は空）"}}
    def test_stream_true_ends_with_finish_then_done(self):
        status, ctype, text = self.post(dict(self.base_body(), stream=True))
        self.assertEqual(status, 200)
        self.assertIn("text/event-stream", ctype)
        self.assertTrue(text.endswith("data: [DONE]\n\n"), repr(text[-40:]))
        lines = [ln[len("data: "):] for ln in text.split("\n") if ln.startswith("data: ")]
        self.assertEqual(lines[-1], "[DONE]")
        last_chunk = json.loads(lines[-2])
        self.assertEqual(last_chunk["object"], "chat.completion.chunk")
        choice = last_chunk["choices"][0]
        self.assertIn(choice["finish_reason"], ("stop", "length"))
        self.assertEqual(choice["delta"]["content"], "")

    # {"責務":{"test_sse_lines_end_with_single_done":"sse_lines の最後のバイト列は data: [DONE] と空行で、[DONE] は一度だけ（正常終了の時）"}}
    def test_sse_lines_end_with_single_done(self):
        gen = {"text": "ab", "stopped": True}
        raw = b"".join(serve_openai.sse_lines("mymodel", gen))
        self.assertTrue(raw.endswith(b"data: [DONE]\n\n"))
        self.assertEqual(raw.count(b"[DONE]"), 1)

    # {"責務":{"test_sse_lines_length_reason":"打ち切り（stopped が偽）の時の最後の finish_reason は length で、その後に [DONE]"}}
    def test_sse_lines_length_reason(self):
        gen = {"text": "ab", "stopped": False}
        raw = b"".join(serve_openai.sse_lines("mymodel", gen)).decode("utf-8")
        lines = [ln[len("data: "):] for ln in raw.split("\n") if ln.startswith("data: ")]
        self.assertEqual(json.loads(lines[-2])["choices"][0]["finish_reason"], "length")
        self.assertEqual(lines[-1], "[DONE]")


if __name__ == "__main__":
    unittest.main()
