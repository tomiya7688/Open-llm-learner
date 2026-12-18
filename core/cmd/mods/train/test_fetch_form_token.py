# 学習画面の「元モデルの取得」欄から入力したトークンの流れを確かめる試験（W16）。
# 入力欄の値は要求の token として model_fetch_op に届き、取得の Authorization に付くこと、
# 出力フォルダ・環境変数・戻り値・エラー文にトークンが残らないことを、ループバックの偽の HF で確かめる。実際の huggingface.co には接続しない。

import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import model_fetch

TOKEN = "hf_FORM_TOKEN_W16_9876543210"
WRONG_TOKEN = "hf_WRONG_FORM_TOKEN_W16_000"
FILES = {"config.json": b'{"arch": "gru"}', "README.md": b"# model"}


# {"責務":{"_FormFakeHF":"偽の HF。正しいトークンの時だけ一覧と取得を返し、受け取った Authorization を記録する"},
#  "処理":["/api/models/org/m/revision/ で一覧を返す","/org/m/resolve/main/ で本体を返す（トークンが違えば 401）"],
#  "副作用":"受け取った Authorization を server の seen_auth へ追加する"}
class _FormFakeHF(BaseHTTPRequestHandler):

    # GET を受け、トークンの一致を見て一覧か本体か 401 を返す
    def do_GET(self):
        auth = self.headers.get("Authorization", "")
        self.server.seen_auth.append(auth)
        if auth != f"Bearer {TOKEN}":
            self.send_response(401)
            self.end_headers()
            return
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

    # 試験の出力を汚さないため、アクセスログは出さない
    def log_message(self, *args):
        pass


# {"責務":{"FormTokenTest":"入力欄のトークンが取得の認証に届き、保存・戻り値・エラー文に残らないことを確かめる（W16）"}}
class FormTokenTest(unittest.TestCase):

    # 偽の HF を別スレッドで起動し、HF_TOKEN の影響を外すために環境変数を退避する
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.server = HTTPServer(("127.0.0.1", 0), _FormFakeHF)
        self.server.seen_auth = []
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self._saved_env = os.environ.pop("HF_TOKEN", None)

    # 偽の HF を止め、環境変数を元に戻す
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()
        if self._saved_env is not None:
            os.environ["HF_TOKEN"] = self._saved_env

    # 指定したフォルダ以下の全ファイルの中身を読む（読めないものは除く）
    def _all_bytes(self, root):
        found = []
        for dirpath, _dirs, names in os.walk(root):
            for name in names:
                path = os.path.join(dirpath, name)
                with open(path, "rb") as f:
                    found.append((path, f.read()))
        return found

    def test_form_token_reaches_fetch_and_is_not_kept(self):
        # 入力欄の値を持つ要求が model_fetch_op に届き、取得の Authorization に付くこと
        out = os.path.join(self.tmp.name, "m")
        res = model_fetch.model_fetch_op({"repo": "org/m", "out": out, "base": self.base, "token": TOKEN})
        self.assertEqual(res["files"], len(FILES))
        self.assertIn(f"Bearer {TOKEN}", self.server.seen_auth)
        # 戻り値には token の値も、その一部も含まれないこと
        self.assertNotIn(TOKEN, json.dumps(res))
        # 保存先（出力フォルダ）と作業場所の中身に、token の値が無いこと
        for root in (out, self.tmp.name):
            for path, body in self._all_bytes(root):
                self.assertNotIn(TOKEN.encode(), body, path)
                self.assertNotIn(TOKEN, path)
        # 環境変数の値にも残っていないこと
        for key, value in os.environ.items():
            self.assertNotIn(TOKEN, value, key)

    def test_wrong_form_token_error_hides_token(self):
        # 違うトークンで 401 になった時、エラー文に入力したトークンの値が出ないこと
        out = os.path.join(self.tmp.name, "bad")
        with self.assertRaises(ValueError) as ctx:
            model_fetch.model_fetch_op({"repo": "org/m", "out": out, "base": self.base, "token": WRONG_TOKEN})
        self.assertNotIn(WRONG_TOKEN, str(ctx.exception))
        self.assertIn(f"Bearer {WRONG_TOKEN}", self.server.seen_auth)
        # 失敗した取得の保存先にも、入力した値が残らないこと
        for path, body in self._all_bytes(self.tmp.name):
            self.assertNotIn(WRONG_TOKEN.encode(), body, path)


if __name__ == "__main__":
    unittest.main()
