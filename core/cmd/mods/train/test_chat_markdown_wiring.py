# チャットの Markdown 検査の配線の試験（W09）。
# {"責務":{"test_chat_markdown_wiring":"markdown_check を OpenAI 互換の応答経路へ配線した時の、既定（無効）と有効時の動きを確かめる"},
#  "処理":["add_markdown_warning の無効・有効・問題なしの三通りを確かめる","with_openai に markdown_check を渡した時だけ、応答の末尾に警告が付くことを確かめる（生成は差し替える）"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"ループバックのポートを一時的に使う"}
import http.server
import json
import tempfile
import threading
import unittest
import urllib.request
from unittest import mock

import serve_openai

# 未閉のコードブロックを含む応答（検査で問題になる文）
BROKEN = "説明\n```python\nprint(1)\n"
# 問題の無い応答（閉じたコードブロックのみ）
CLEAN = "説明\n```python\nprint(1)\n```\n"


class AddMarkdownWarningTest(unittest.TestCase):
    # {"責務":{"AddMarkdownWarningTest":"add_markdown_warning の三通りの動きを確かめる"},"引数":{},"戻り値":{},"副作用":{}}

    # 既定（無効）では、問題のある文でも変えずに返す（従来の挙動）。
    def test_disabled_by_default_returns_text_unchanged(self):
        self.assertEqual(serve_openai.add_markdown_warning(BROKEN), BROKEN)
        self.assertEqual(serve_openai.add_markdown_warning(BROKEN, enabled=False), BROKEN)

    # 有効でも問題が無ければ、文は変えない。
    def test_enabled_with_clean_text_returns_text_unchanged(self):
        self.assertEqual(serve_openai.add_markdown_warning(CLEAN, enabled=True), CLEAN)

    # 有効で問題があれば、本文に続けて空行と警告の行を付ける。
    def test_enabled_with_broken_text_appends_warning(self):
        out = serve_openai.add_markdown_warning(BROKEN, enabled=True)
        self.assertTrue(out.startswith(BROKEN + "\n\n[表示の注意] "))
        self.assertIn("コードブロックが閉じていません", out)


class MarkdownWiringServerTest(unittest.TestCase):
    # {"責務":{"MarkdownWiringServerTest":"with_openai の markdown_check が、POST の応答（非ストリームと SSE）に効くかを確かめる"},"引数":{},"戻り値":{},"副作用":{}}

    # 一時フォルダの名前だけを使い、生成は generate_text の差し替えで固定する。
    def _serve(self, markdown_check):
        handler = serve_openai.with_openai(http.server.BaseHTTPRequestHandler, "ngram", [self.tmp.name],
                                           markdown_check=markdown_check)
        srv = http.server.HTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return f"http://127.0.0.1:{srv.server_address[1]}"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.model_name = self.tmp.name.rsplit("/", 1)[-1]

    # 要求を一つ送り、応答の本文（bytes）を返す。
    def _post(self, base, stream=False):
        body = json.dumps({"model": self.model_name, "stream": stream,
                           "messages": [{"role": "user", "content": "こんにちは"}]}).encode("utf-8")
        req = urllib.request.Request(base + "/v1/chat/completions", data=body,
                                     headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=10) as res:
            return res.read()

    # 既定（markdown_check 無し）では、問題のある応答もそのまま返る（既定の挙動は変えない）。
    def test_default_off_does_not_touch_response(self):
        base = self._serve(markdown_check=False)
        with mock.patch.object(serve_openai, "generate_text", return_value={"text": BROKEN, "tokens": 3, "stopped": True}):
            doc = json.loads(self._post(base))
        self.assertEqual(doc["choices"][0]["message"]["content"], BROKEN)

    # 有効にすると、非ストリームの応答の末尾に警告が付く。
    def test_enabled_appends_warning_to_chat_response(self):
        base = self._serve(markdown_check=True)
        with mock.patch.object(serve_openai, "generate_text", return_value={"text": BROKEN, "tokens": 3, "stopped": True}):
            doc = json.loads(self._post(base))
        content = doc["choices"][0]["message"]["content"]
        self.assertTrue(content.startswith(BROKEN + "\n\n[表示の注意] "))

    # 有効で問題の無い応答は、非ストリームでも変わらない。
    def test_enabled_leaves_clean_response_unchanged(self):
        base = self._serve(markdown_check=True)
        with mock.patch.object(serve_openai, "generate_text", return_value={"text": CLEAN, "tokens": 3, "stopped": True}):
            doc = json.loads(self._post(base))
        self.assertEqual(doc["choices"][0]["message"]["content"], CLEAN)

    # 有効にすると、SSE（stream: true）の本文にも警告の文字が流れる。
    def test_enabled_warning_reaches_stream(self):
        base = self._serve(markdown_check=True)
        with mock.patch.object(serve_openai, "generate_text", return_value={"text": BROKEN, "tokens": 3, "stopped": True}):
            raw = self._post(base, stream=True).decode("utf-8")
        streamed = "".join(
            json.loads(line[len("data: "):])["choices"][0]["delta"].get("content", "")
            for line in raw.split("\n\n")
            if line.startswith("data: ") and line != "data: [DONE]"
        )
        self.assertEqual(streamed, BROKEN + "\n\n[表示の注意] コードブロックが閉じていません")


if __name__ == "__main__":
    unittest.main()
