# Hugging Face のトークンを一度だけ使い、保存もエラー文への出力もしないことを確かめる試験（U942）。
# 偽の Hugging Face（ループバックの http.server）に対して、取得・失敗・空のトークンの三つを確かめる。実際の huggingface.co には接続しない。
# {"責務":{"module":"トークン付きの取得後に設定・出力へ残らないこと、失敗時のエラー文に含まれないこと、空のトークンを拒否すること"}}
import io
import json
import os
import tempfile
import threading
import unittest
from contextlib import redirect_stderr
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

import model_fetch

TOKEN = "hf_SECRET_TOKEN_U942_0123456789"
FILES = {"config.json": b'{"arch": "gru"}', "weights/model.safetensors": b"\x00" * 64, "README.md": b"# x"}


class _FakeHF(BaseHTTPRequestHandler):
    # {"責務":{"do_GET":"偽の HF。正しいトークンの時だけ一覧と取得を返し、受け取った Authorization を記録する"},
    #  "副作用":"記録（認証の一覧）を、テストの持つ一覧へ追加する"}
    def do_GET(self):
        auth = self.headers.get("Authorization", "")
        self.server.seen_auth.append(auth)
        if auth != f"Bearer {TOKEN}":
            # トークンが無い、または違う時は 401
            self.send_response(401)
            self.end_headers()
            return
        if self.path.startswith("/api/models/org/m/revision/"):
            body = json.dumps({"siblings": [{"rfilename": n} for n in FILES]}).encode()
        elif self.path.startswith("/org/m/resolve/main/"):
            if self.server.mode == "fail":
                # 失敗の試験：ファイルの取得に 500 を返す（再試行の後に失敗させる）
                self.send_response(500)
                self.end_headers()
                return
            name = self.path[len("/org/m/resolve/main/"):]
            if name not in FILES:
                self.send_response(404)
                self.end_headers()
                return
            body = FILES[name]
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        # 試験の出力を汚さないため、アクセスログは出さない
        pass


class TokenOnceTest(unittest.TestCase):
    # {"責務":{"TokenOnceTest":"トークンの一度だけの利用、非保存、エラー文の伏せ、空の拒否を確かめる（U942）"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.server = HTTPServer(("127.0.0.1", 0), _FakeHF)
        self.server.mode = "ok"
        self.server.seen_auth = []
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self._saved_token_state = dict(model_fetch._TOKEN)
        model_fetch._TOKEN.update(done=False, value=None)
        self._saved_env = {k: os.environ.get(k) for k in ("HF_TOKEN", "HOME", "XDG_CONFIG_HOME")}
        os.environ.pop("HF_TOKEN", None)
        os.environ["HOME"] = self.tmp.name
        os.environ["XDG_CONFIG_HOME"] = os.path.join(self.tmp.name, "config")

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        model_fetch._TOKEN.update(self._saved_token_state)
        for k, v in self._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def _all_text_files(self, root):
        # 処理：フォルダの中の全ファイルの本文を読み、(パス, バイト列) の一覧を返す（バイナリも含む）
        found = []
        for dirpath, _dirs, names in os.walk(root):
            for n in names:
                path = os.path.join(dirpath, n)
                with open(path, "rb") as f:
                    found.append((path, f.read()))
        return found

    def test_token_is_used_once_and_not_saved(self):
        # (a) トークンで取得した後、出力フォルダ・設定の置き場・環境変数に token の文字列が無いこと
        out = os.path.join(self.tmp.name, "m")
        res = model_fetch.fetch("org/m", out, base=self.base, token=TOKEN)
        self.assertEqual(len(res["manifest"]["files"]), len(FILES))
        # 認証が実際に使われたこと（偽の HF が正しい Bearer を受けたこと）
        self.assertIn(f"Bearer {TOKEN}", self.server.seen_auth)
        # 出力フォルダと、設定の置き場（HOME・XDG_CONFIG_HOME）に token が無いこと
        for root in (out, self.tmp.name):
            for path, body in self._all_text_files(root):
                self.assertNotIn(TOKEN.encode(), body, path)
                self.assertNotIn(TOKEN, path)
        # 環境変数に token が残っていないこと
        for k, v in os.environ.items():
            self.assertNotIn(TOKEN, v, k)
        # manifest にも token が無いこと
        with open(os.path.join(out, "manifest.json"), encoding="utf-8") as f:
            self.assertNotIn(TOKEN, f.read())

    def test_cli_path_does_not_keep_token_after_run(self):
        # (a') CLI の入口（HF_TOKEN から読む）でも、取得の後に保存・記憶を残さないこと
        out = os.path.join(self.tmp.name, "cli")
        os.environ["HF_TOKEN"] = TOKEN
        code = model_fetch.main(["org/m", "--out", out, "--base-url", self.base])
        self.assertEqual(code, 0)
        self.assertIn(f"Bearer {TOKEN}", self.server.seen_auth)
        for path, body in self._all_text_files(out):
            self.assertNotIn(TOKEN.encode(), body, path)
        # 取得の後は、モジュールに保持していた値も捨てられていること
        self.assertIsNone(model_fetch._TOKEN["value"])
        self.assertFalse(model_fetch._TOKEN["done"])

    def test_error_message_does_not_contain_token(self):
        # (b) 取得が失敗した時のエラー文に token が含まれないこと（認証が通らない 401 と、ファイル取得の 500 の両方）
        out = os.path.join(self.tmp.name, "bad")
        with self.assertRaises(ValueError) as cm:
            model_fetch.fetch("org/m", out, base=self.base, token="hf_wrong_0000")
        self.assertNotIn(TOKEN, str(cm.exception))

        self.server.mode = "fail"
        with mock.patch.object(model_fetch, "RETRY_WAIT", 0.0):
            with self.assertRaises(ValueError) as cm:
                model_fetch.fetch("org/m", os.path.join(self.tmp.name, "fail"), base=self.base, token=TOKEN)
        self.assertNotIn(TOKEN, str(cm.exception))

        # CLI の表示（標準エラー）にも token が出ないこと
        self.server.mode = "ok"
        err = io.StringIO()
        with redirect_stderr(err):
            code = model_fetch.main(["org/m", "--out", os.path.join(self.tmp.name, "cli-bad"), "--base-url", self.base])
        self.assertEqual(code, 2)
        self.assertNotIn(TOKEN, err.getvalue())

    def test_redact_masks_token_only(self):
        # (b') 伏せる関数は、トークンを *** に置き換え、トークンが無い時や空の時は文字列を変えないこと
        self.assertEqual(model_fetch._redact(f"x {TOKEN} y", TOKEN), "x *** y")
        self.assertEqual(model_fetch._redact("abc", TOKEN), "abc")
        self.assertEqual(model_fetch._redact("abc", None), "abc")
        self.assertEqual(model_fetch._redact("abc", ""), "abc")

    def test_empty_token_is_refused(self):
        # (c) トークンが空の時は拒否し、要求を送らないこと
        out = os.path.join(self.tmp.name, "empty")
        for bad in ("", "   ", "\n"):
            with self.assertRaises(ValueError):
                model_fetch.fetch("org/m", out, base=self.base, token=bad)
        with self.assertRaises(ValueError):
            model_fetch.fetch("org/m", out, base=self.base, token=123)
        self.assertEqual(self.server.seen_auth, [])


if __name__ == "__main__":
    unittest.main()
