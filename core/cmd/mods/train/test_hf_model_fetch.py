# hf_model_fetch（U3811）の試験。ローカルの http.server を別スレッドで動かし、ネットワークに出ずに確かめる。
# 3 MB のファイルを取得し、途中で接続を閉じた後に Range で続きから取れること、認証エラーでトークンが出ないことを確かめる。

import hashlib
import http.server
import os
import random
import tempfile
import threading
import unittest
from unittest import mock

import hf_model_fetch

SIZE = 3 * 1024 * 1024
REPO = "owner/tiny-model"
FILENAME = "model.gguf"
TOKEN = "hf_TESTSECRET_123456"


# {"責務":{"_make_handler":"テスト用の HTTP ハンドラを作る（応答の仕方を外から変えられる）"},
#  "処理":["/owner/tiny-model/resolve/main/model.gguf で本体を返す","state の mode に従って 200 全体・途中切断・206 続き・401/403/404 を返す","受け取った Range と Authorization を state に記録する"],
#  "引数":{"state":"応答の設定と記録を入れる dict"},
#  "戻り値":"BaseHTTPRequestHandler の派生クラス",
#  "副作用":{"ネットワーク":"ローカルの待ち受けに応答する"}}
def _make_handler(state):

    class Handler(http.server.BaseHTTPRequestHandler):

        # GET を受けて state の mode に従って応答する
        def do_GET(self):
            state["requests"].append({"range": self.headers.get("Range"), "auth": self.headers.get("Authorization")})
            path_ok = self.path == f"/{REPO}/resolve/main/{FILENAME}"
            if not path_ok:
                self.send_error(404)
                return
            mode = state["mode"]
            body = state["body"]
            if mode in (401, 403, 404):
                self.send_error(mode)
                return
            rng = self.headers.get("Range")
            if rng and rng.startswith("bytes=") and state.get("support_range", True):
                start = int(rng[len("bytes="):].rstrip("-"))
                part = body[start:]
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {start}-{len(body) - 1}/{len(body)}")
                self.send_header("Content-Length", str(len(part)))
                self.end_headers()
                self.wfile.write(part)
                return
            # 途中切断のテストでは、全体の長さを宣言してから半分だけ送り、接続を閉じる
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if state["cut_after"] is not None:
                self.wfile.write(body[: state["cut_after"]])
                self.wfile.flush()
                state["cut_after"] = None
                self.close_connection = True
                return
            self.wfile.write(body)

        # 標準のアクセスログは試験の出力を汚すため出さない
        def log_message(self, format, *args):
            return

    return Handler


# {"責務":{"TestFetchFile":"fetch_file の完了・再開・認証エラー・トークンの秘匿を確かめる"},
#  "処理":["3 MB の本体を用意し、ローカルの HTTP サーバを別スレッドで起動する","BASE_URL をローカルへ差し替え、NO_PROXY で 127.0.0.1 を直接つなぐ","途中切断→再実行で Range 付きの続きになり、全体の SHA-256 が一致することを確かめる","401・403・404 で ValueError になり、トークンを含まないことを確かめる"],
#  "引数":{},"戻り値":{},
#  "副作用":{"ファイル":"一時ディレクトリに取得結果を作り、終了時に消す","ネットワーク":"127.0.0.1 の一時サーバにのみ接続する"}}
class TestFetchFile(unittest.TestCase):

    # 試験用のサーバと本体を用意し、取得先を 127.0.0.1 へ向ける
    def setUp(self):
        self.body = random.Random(12345).randbytes(SIZE)
        self.state = {"mode": 200, "body": self.body, "cut_after": None, "requests": []}
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _make_handler(self.state))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.tmp = tempfile.TemporaryDirectory()
        self.dest = self.tmp.name
        # 127.0.0.1 は環境変数のプロキシを通さない（直接つなぐ）
        self.env = mock.patch.dict(os.environ, {"NO_PROXY": "127.0.0.1,localhost", "no_proxy": "127.0.0.1,localhost"})
        self.env.start()
        self.base_patch = mock.patch.object(hf_model_fetch, "BASE_URL", self.base)
        self.base_patch.start()

    # サーバと一時ディレクトリを後始末する
    def tearDown(self):
        self.base_patch.stop()
        self.env.stop()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.tmp.cleanup()

    # 取得結果の SHA-256 を返す
    def _sha(self, data):
        return hashlib.sha256(data).hexdigest()

    # 一度で全体を取れて、最終名に 3 MB が保存されることを確かめる
    def test_full_download(self):
        path = hf_model_fetch.fetch_file(REPO, FILENAME, self.dest, chunk=64 * 1024)
        self.assertEqual(path, os.path.join(self.dest, FILENAME))
        with open(path, "rb") as f:
            self.assertEqual(self._sha(f.read()), self._sha(self.body))
        self.assertFalse(os.path.exists(path + ".part"))

    # 途中で接続が閉じられた時は例外になり、.part が残ることを確かめる
    # 次の実行は Range 付きで続きを取り、最終的な内容が全体と一致することを確かめる
    def test_resume_after_cut_connection(self):
        self.state["cut_after"] = SIZE // 2
        with self.assertRaises(OSError):
            hf_model_fetch.fetch_file(REPO, FILENAME, self.dest, chunk=64 * 1024)
        part = os.path.join(self.dest, FILENAME + ".part")
        self.assertFalse(os.path.exists(os.path.join(self.dest, FILENAME)))
        self.assertTrue(os.path.exists(part))
        cut_size = os.path.getsize(part)
        self.assertGreater(cut_size, 0)
        self.assertLess(cut_size, SIZE)

        path = hf_model_fetch.fetch_file(REPO, FILENAME, self.dest, chunk=64 * 1024)

        # 二回目の要求は .part の続き位置から Range を付けていること
        self.assertEqual(self.state["requests"][-1]["range"], f"bytes={cut_size}-")
        with open(path, "rb") as f:
            self.assertEqual(self._sha(f.read()), self._sha(self.body))
        self.assertFalse(os.path.exists(part))

    # 401・403・404 は ValueError になり、メッセージにトークンが含まれないことを確かめる
    def test_auth_and_not_found_errors_hide_token(self):
        for code in (401, 403, 404):
            with self.subTest(code=code):
                self.state["mode"] = code
                with self.assertRaises(ValueError) as cm:
                    hf_model_fetch.fetch_file(REPO, FILENAME, self.dest, token=TOKEN)
                msg = str(cm.exception)
                self.assertNotIn(TOKEN, msg)
                self.assertIn(str(code), msg)
                self.assertTrue(any("぀" <= ch <= "鿿" for ch in msg), "説明は日本語で書くこと")
        # トークンは Bearer として送られていること
        self.assertEqual(self.state["requests"][-1]["auth"], f"Bearer {TOKEN}")

    # Range に対応しないサーバでは .part を先頭から書き直し、全体が一致することを確かめる
    def test_server_without_range_restarts(self):
        with open(os.path.join(self.dest, FILENAME + ".part"), "wb") as f:
            f.write(b"stale-bytes")
        self.state["support_range"] = False
        path = hf_model_fetch.fetch_file(REPO, FILENAME, self.dest, chunk=64 * 1024)
        with open(path, "rb") as f:
            self.assertEqual(self._sha(f.read()), self._sha(self.body))

    # progress を渡すと chunk ごとに (累計, 全体) が呼ばれ、累計は増え続けて全体に届くことを確かめる
    def test_progress_callback_sequence(self):
        calls = []
        chunk = 64 * 1024
        hf_model_fetch.fetch_file(REPO, FILENAME, self.dest, chunk=chunk, progress=lambda done, total: calls.append((done, total)))
        expected_count = (SIZE + chunk - 1) // chunk
        self.assertEqual(len(calls), expected_count)
        dones = [d for d, _ in calls]
        self.assertEqual(dones, sorted(dones))
        self.assertEqual(len(set(dones)), len(dones))
        self.assertEqual(dones[-1], SIZE)
        self.assertTrue(all(t == SIZE for _, t in calls))


if __name__ == "__main__":
    unittest.main()
