# OpenAI 互換の配信口のストリーム応答の試験（U947）。
# {"責務":{"test_openai_stream":"stream なし・stream: false の形、stream: true の SSE、途中の例外では error の行を出さず [DONE] で終えること、各行の JSON を確かめる"},
#  "処理":["ngram の成果物を一時フォルダに作り、トークン付きの配信を立てる","非ストリームと同じ内容の SSE を比べ、最後が [DONE] であることを確かめる","途中で失敗する生成器を sse_lines に渡し、error の行が無く [DONE] で終わることを確かめる（U2502）"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダとループバックのポートを使う"}
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

import ngram
import serve_main
import serve_openai

TOKEN = "s" * 32
MSG = [{"role": "user", "content": "a"}]


class OpenAIStreamTest(unittest.TestCase):
    # {"責務":{"OpenAIStreamTest":"OpenAI 互換の配信口のストリーム応答の試験"},"引数":{},"戻り値":{},"副作用":{}}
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
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, resp.headers.get("Content-Type", ""), resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            return exc.code, exc.headers.get("Content-Type", ""), exc.read().decode("utf-8")

    # {"責務":{"data_lines":"SSE の本文から data: の行の中身（JSON か [DONE]）を順に取り出す"},
    #  "引数":{"text":"SSE の本文"},"戻り値":"data: の後ろの文字列の一覧","エラー":"なし"}
    @staticmethod
    def data_lines(text):
        return [ln[len("data: "):] for ln in text.split("\n") if ln.startswith("data: ")]

    def test_no_stream_shape_is_unchanged(self):
        # stream が無い時と false の時は、今と同じ chat.completion の JSON
        for extra in ({}, {"stream": False}):
            body = dict({"model": "mymodel", "messages": MSG, "max_tokens": 4}, **extra)
            status, ctype, text = self.post(body)
            self.assertEqual(status, 200)
            self.assertIn("application/json", ctype)
            doc = json.loads(text)
            self.assertEqual(doc["object"], "chat.completion")
            self.assertEqual(doc["choices"][0]["message"]["role"], "assistant")
            self.assertEqual(sorted(doc.keys()), ["choices", "created", "id", "model", "object", "usage"])

    def test_stream_true_is_sse_ending_with_done(self):
        status, ctype, text = self.post({"model": "mymodel", "messages": MSG, "max_tokens": 6, "stream": True})
        self.assertEqual(status, 200)
        self.assertIn("text/event-stream", ctype)
        lines = self.data_lines(text)
        self.assertGreaterEqual(len(lines), 2)
        self.assertEqual(lines[-1], "[DONE]")
        self.assertEqual(lines.count("[DONE]"), 1)

    def test_stream_content_matches_non_stream(self):
        # 同じ seed・温度 0 の既定なら、連結した content は非ストリームの本文と同じ
        body = {"model": "mymodel", "messages": MSG, "max_tokens": 8, "seed": 0}
        _, _, plain = self.post(body)
        expect = json.loads(plain)["choices"][0]["message"]["content"]
        _, _, text = self.post(dict(body, stream=True))
        pieces = [json.loads(x) for x in self.data_lines(text)[:-1]]
        joined = "".join(p["choices"][0]["delta"]["content"] for p in pieces)
        self.assertEqual(joined, expect)

    def test_every_data_line_is_json_chunk(self):
        _, _, text = self.post({"model": "mymodel", "messages": MSG, "max_tokens": 4, "stream": True})
        for raw in self.data_lines(text)[:-1]:
            doc = json.loads(raw)
            self.assertEqual(doc["object"], "chat.completion.chunk")
            choice = doc["choices"][0]
            self.assertIsInstance(choice["delta"]["content"], str)
        last = json.loads(self.data_lines(text)[-2])
        self.assertIn(last["choices"][0]["finish_reason"], ("stop", "length"))

    def test_stream_must_be_boolean(self):
        status, _, _ = self.post({"model": "mymodel", "messages": MSG, "stream": "yes"})
        self.assertEqual(status, 400)


class MidStreamFailureTest(unittest.TestCase):
    # {"責務":{"MidStreamFailureTest":"途中で例外が起きた時の error の行と [DONE] を確かめる"},"引数":{},"戻り値":{},"副作用":{}}
    @staticmethod
    def failing_pieces():
        yield "a"
        yield "b"
        raise RuntimeError("途中で壊れた")

    def test_cut_short_without_error_or_reason_then_done(self):
        # U2502: 途中で失敗したら error の行も理由も出さず、その時点までの本文と [DONE] で終える
        gen = {"text": "ab", "tokens": 2, "stopped": True}
        lines = list(serve_openai.sse_lines("mymodel", gen, pieces=self.failing_pieces()))
        texts = [ln.decode("utf-8") for ln in lines]
        self.assertEqual(texts[-1], "data: [DONE]\n\n")
        self.assertNotIn("error", "".join(texts))
        # 最後の行の前まで全部が chunk で、finish_reason の行は無い（受け取る側は incomplete になる）
        chunks = [json.loads(ln[len("data: "):].strip()) for ln in texts[:-1]]
        self.assertTrue(all(c["object"] == "chat.completion.chunk" for c in chunks))
        self.assertTrue(all(c["choices"][0]["finish_reason"] is None for c in chunks))
        self.assertEqual("".join(c["choices"][0]["delta"]["content"] for c in chunks), "ab")

    def test_normal_end_has_finish_reason_then_done(self):
        gen = {"text": "xy", "tokens": 2, "stopped": False}
        texts = [ln.decode("utf-8") for ln in serve_openai.sse_lines("mymodel", gen)]
        self.assertEqual(texts[-1], "data: [DONE]\n\n")
        last = json.loads(texts[-2][len("data: "):].strip())
        self.assertEqual(last["choices"][0]["finish_reason"], "length")
        self.assertNotIn("error", "".join(texts))

    def test_each_line_is_one_data_line_with_blank_line(self):
        gen = {"text": "日本", "tokens": 2, "stopped": True}
        for ln in serve_openai.sse_lines("mymodel", gen):
            s = ln.decode("utf-8")
            self.assertTrue(s.startswith("data: "))
            self.assertTrue(s.endswith("\n\n"))
            self.assertEqual(s.count("\n"), 2)


if __name__ == "__main__":
    unittest.main()
