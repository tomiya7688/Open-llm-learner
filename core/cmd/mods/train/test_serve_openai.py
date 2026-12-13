# OpenAI 互換の配信口の試験（U715）。
# {"責務":{"test_serve_openai":"GET /v1/models と POST /v1/chat/completions の形・認証・誤りを確かめる"},
#  "処理":["ngram の成果物を一時フォルダに作り、トークン付きの配信を立てる","一覧・応答の形、認証なしの 401、不正な JSON の 400、未知モデルの 404、stream の 400 を確かめる"],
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

TOKEN = "t" * 32


class ServeOpenAITest(unittest.TestCase):
    # {"責務":{"ServeOpenAITest":"OpenAI 互換の配信口の試験"},"引数":{},"戻り値":{},"副作用":{}}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabc\n")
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

    def call(self, method, path, body=None, raw=None, auth=True):
        data = raw if raw is not None else (None if body is None else json.dumps(body).encode("utf-8"))
        req = urllib.request.Request(self.base + path, data=data, method=method, headers={"Content-Type": "application/json"})
        if auth:
            req.add_header("Authorization", "Bearer " + TOKEN)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_models_list_shape(self):
        status, doc = self.call("GET", "/v1/models")
        self.assertEqual(status, 200)
        self.assertEqual(doc["object"], "list")
        self.assertEqual([m["id"] for m in doc["data"]], ["mymodel"])
        self.assertEqual(doc["data"][0]["object"], "model")

    def test_chat_completion_shape(self):
        status, doc = self.call("POST", "/v1/chat/completions",
                                {"model": "mymodel", "messages": [{"role": "user", "content": "a"}], "max_tokens": 4})
        self.assertEqual(status, 200)
        self.assertEqual(doc["object"], "chat.completion")
        choice = doc["choices"][0]
        self.assertEqual(choice["message"]["role"], "assistant")
        self.assertIsInstance(choice["message"]["content"], str)
        self.assertIn(choice["finish_reason"], ("stop", "length"))
        self.assertIn("total_tokens", doc["usage"])

    def test_model_may_be_omitted(self):
        status, doc = self.call("POST", "/v1/chat/completions", {"messages": [{"role": "user", "content": "a"}]})
        self.assertEqual(status, 200)
        self.assertEqual(doc["model"], "mymodel")

    def test_no_token_is_401(self):
        self.assertEqual(self.call("GET", "/v1/models", auth=False)[0], 401)
        status, _ = self.call("POST", "/v1/chat/completions", {"messages": [{"role": "user", "content": "a"}]}, auth=False)
        self.assertEqual(status, 401)

    def test_invalid_json_is_400(self):
        status, doc = self.call("POST", "/v1/chat/completions", raw=b"{not json")
        self.assertEqual(status, 400)
        self.assertIn("error", doc)

    def test_unknown_model_is_404(self):
        status, _ = self.call("POST", "/v1/chat/completions",
                              {"model": "nope", "messages": [{"role": "user", "content": "a"}]})
        self.assertEqual(status, 404)

    def test_stream_and_bad_messages_are_400(self):
        msg = [{"role": "user", "content": "a"}]
        self.assertEqual(self.call("POST", "/v1/chat/completions", {"messages": msg, "stream": "yes"})[0], 400)
        self.assertEqual(self.call("POST", "/v1/chat/completions", {"messages": []})[0], 400)
        self.assertEqual(self.call("POST", "/v1/chat/completions", {"messages": msg, "max_tokens": 0})[0], 400)


if __name__ == "__main__":
    unittest.main()
