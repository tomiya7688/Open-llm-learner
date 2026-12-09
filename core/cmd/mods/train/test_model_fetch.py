# オープンウェイトの取得（model_fetch.py）の試験（U208）。偽の Hugging Face（ループバック）で、一覧・取得・検査・manifest を確かめる。
# {"責務":{"module":"接続先の検査、パス検査、パターン絞り込み、sha256 と manifest、既存の上書き拒否"}}
import hashlib
import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import model_fetch

FILES = {"config.json": b'{"arch": "gru"}', "weights/model.safetensors": b"\x00" * 64, "README.md": b"# x"}


class _HF(BaseHTTPRequestHandler):
    # {"責務":{"do_GET":"一覧（api/models）と resolve の取得を、偽の HF として返す"}}
    def do_GET(self):
        if self.path.startswith("/api/models/org/m/revision/"):
            body = json.dumps({"siblings": [{"rfilename": n} for n in FILES]}).encode()
        elif self.path.startswith("/org/m/resolve/main/"):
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
        pass


class ModelFetchTest(unittest.TestCase):
    # {"責務":{"setUp":"偽の HF を起動する"}}
    def setUp(self):
        self.srv = HTTPServer(("127.0.0.1", 0), _HF)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"
        self.tmp = tempfile.TemporaryDirectory()

    # {"責務":{"tearDown":"偽サーバーと一時フォルダを片付ける"}}
    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.tmp.cleanup()

    def test_fetches_all_with_checksums_and_manifest(self):
        out = os.path.join(self.tmp.name, "m")
        res = model_fetch.fetch("org/m", out, base=self.base)
        m = res["manifest"]
        self.assertEqual({f["name"] for f in m["files"]}, set(FILES))
        for f in m["files"]:
            data = FILES[f["name"]]
            self.assertEqual(f["sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual(f["bytes"], len(data))
            with open(os.path.join(out, f["name"]), "rb") as fh:
                self.assertEqual(fh.read(), data)
        with open(os.path.join(out, "manifest.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["repo"], "org/m")

    def test_include_pattern_limits_files(self):
        out = os.path.join(self.tmp.name, "m")
        res = model_fetch.fetch("org/m", out, include=["*.json"], base=self.base)
        self.assertEqual([f["name"] for f in res["manifest"]["files"]], ["config.json"])

    def test_existing_output_is_not_overwritten(self):
        out = os.path.join(self.tmp.name, "m")
        model_fetch.fetch("org/m", out, base=self.base)
        with self.assertRaises(ValueError):
            model_fetch.fetch("org/m", out, base=self.base)

    def test_remote_host_is_refused(self):
        with self.assertRaises(ValueError):
            model_fetch.fetch("org/m", os.path.join(self.tmp.name, "m"), base="http://example.com")
        with self.assertRaises(ValueError):
            model_fetch.fetch("org/m", os.path.join(self.tmp.name, "m"), base="http://huggingface.co")

    def test_unsafe_names_and_repos_are_refused(self):
        for bad in ("../x", "/etc/x", "a/../b", "a\\b", ""):
            with self.subTest(name=bad):
                with self.assertRaises(ValueError):
                    model_fetch.safe_name(bad)
        with self.assertRaises(ValueError):
            model_fetch.fetch("../x", os.path.join(self.tmp.name, "m"), base=self.base)

    def test_no_matching_file_is_an_error(self):
        with self.assertRaises(ValueError):
            model_fetch.fetch("org/m", os.path.join(self.tmp.name, "m"), include=["*.bin"], base=self.base)

    def test_main_returns_2_on_refusal(self):
        code = model_fetch.main(["org/m", "--out", os.path.join(self.tmp.name, "m"), "--base-url", "http://example.com"])
        self.assertEqual(code, 2)


class TokenTest(unittest.TestCase):
    # {"責務":{"TokenTest":"HF_TOKEN の有無と、端末でない時に尋ねないことを確かめる（U216）"}}
    def setUp(self):
        self._saved = dict(model_fetch._TOKEN)
        model_fetch._TOKEN.update(done=False, value=None)

    def tearDown(self):
        model_fetch._TOKEN.update(self._saved)
        os.environ.pop("HF_TOKEN", None)

    def test_env_token_is_used(self):
        os.environ["HF_TOKEN"] = "hf_test"
        self.assertEqual(model_fetch._token(), "hf_test")

    def test_no_token_when_not_a_terminal(self):
        os.environ.pop("HF_TOKEN", None)
        self.assertIsNone(model_fetch._token())


if __name__ == "__main__":
    unittest.main()
