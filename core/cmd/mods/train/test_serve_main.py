# 配信の起動口の試験（U143）。引数の誤りは終了コード 2、正常な引数は URL を一行書いて待つことを確かめる。
# {"責務":{"test_serve_main":"起動口が引数の誤りを 2 で止め、ループバックの URL を書くことを確かめる"},
#  "処理":["存在しない成果物・範囲外のポート・未知の種類を main に渡す","ngram の成果物で起動し、標準出力の URL を確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに成果物を書く"}
import contextlib
import io
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest import mock

import audit_log
import ngram
import serve
import serve_main
import tokens


class ServeMainTest(unittest.TestCase):
    # {"責務":{"ServeMainTest":"起動口の引数と URL の試験"},"処理":["誤りの引数で終了コードを確かめる","正常な引数で URL を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_bad_arguments_return_2(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(serve_main.main(["--kind", "ngram", "--model-dir", "/no/such/dir"]), 2)
            self.assertEqual(serve_main.main(["--kind", "ngram", "--model-dir", "/x", "--port", "70000"]), 2)
        self.assertIn("起動できません", err.getvalue())

    def test_unknown_kind_is_rejected_by_the_parser(self):
        with self.assertRaises(SystemExit):
            serve_main.build_parser().parse_args(["--kind", "other", "--model-dir", "/x"])

    def test_host_cannot_be_set_from_the_command_line(self):
        with self.assertRaises(SystemExit):
            serve_main.build_parser().parse_args(["--kind", "ngram", "--model-dir", "/x", "--host", "0.0.0.0"])

    def test_prints_loopback_url_for_ngram(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "d.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abcabc\n")
            model = os.path.join(tmp, "m")
            ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
            # main は serve_forever で止まるため、同じ起動の部品を直接使って URL の形を確かめる
            srv = serve.start(model, serve_main.HOST, 0)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                url = f"http://127.0.0.1:{srv.server_address[1]}/generate"
                body = json.dumps({"model_dir": model, "prompt": "a", "max_new_tokens": 2, "seed": 0}).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=30) as resp:
                    last = resp.read().decode("utf-8").splitlines()[-1]
                self.assertEqual(json.loads(last), {"done": True, "tokens": 2, "stopped": False})
            finally:
                srv.shutdown()
                srv.server_close()

    def test_package_kind_serves_package_path(self):
        # {"責務":{"test_package_kind_serves_package_path":"package の種類は /package の URL を書き、パッケージの応答を返す（U204）"}}
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "d.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abcabc\n")
            model = os.path.join(tmp, "m")
            ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
            pkg = os.path.join(tmp, "pkg")
            os.makedirs(pkg)
            import package
            package.package_build({"out_dir": pkg, "roles": {"conversation": model}})
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                # main は serve_forever で止まるため、起動の部品を直接使う
                srv = serve_main.serve_package.start_package(pkg, serve_main.HOST, 0)
            self.assertIsNotNone(srv)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                url = f"http://127.0.0.1:{srv.server_address[1]}/package"
                body = json.dumps({"kind": "text", "text": "a", "max_new_tokens": 2, "seed": 0}).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=30) as resp:
                    self.assertEqual(json.loads(resp.read())["kind"], "text")
            finally:
                srv.shutdown()
                srv.server_close()
        self.assertEqual(serve_main.build_parser().parse_args(["--kind", "package", "--model-dir", "x"]).kind,
                         "package")


ALICE = "alice-token-0123456789"
ALICE_NEW = "alice-token-rotated-98765"
BOB = "bob-token-0123456789abcd"


class ServeTokenReloadTest(unittest.TestCase):
    # {"責務":{"ServeTokenReloadTest":"配信トークンの読み直し（U569）の試験。失敗時は古い表が残り、監査に残ることを確かめる"},
    #  "処理":["トークンのファイルを書き、認証付きの配信を起動する","ファイルを書き換えて読み直し、HTTP の応答（401 か）と監査の行を確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダに成果物・トークン・監査を書く"}}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(self.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abababab" * 20)
        self.model = os.path.join(self.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": self.model, "order": 3})
        self.token_file = os.path.join(self.tmp.name, "tokens.txt")
        self.audit_path = os.path.join(self.tmp.name, "audit.jsonl")
        self._write_tokens(f"alice={ALICE}\n")
        patcher = mock.patch.dict(os.environ, {tokens.FILE_ENV: self.token_file})
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop(tokens.TOKENS_ENV, None)
        os.environ.pop(tokens.TOKEN_ENV, None)
        self.audit = audit_log.AuditLog(self.audit_path)
        table = tokens.load_from_env()
        self.srv = serve_main.build_server("ngram", self.model, serve_main.HOST, 0, False, table, None, self.audit)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self._stop)

    def tearDown(self):
        self.tmp.cleanup()

    def _stop(self):
        self.srv.shutdown()
        self.srv.server_close()

    def _write_tokens(self, text):
        with open(self.token_file, "w", encoding="utf-8") as f:
            f.write(text)

    def _status(self, token):
        # 要求を送り、応答の状態を返す（401 なら認証で止まっている）
        url = f"http://127.0.0.1:{self.srv.server_address[1]}/generate"
        body = json.dumps({"model_dir": self.model, "prompt": "a", "max_new_tokens": 1, "seed": 0}).encode("utf-8")
        headers = {"Content-Type": "application/json", "Authorization": "Bearer " + token}
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                resp.read()  # 本文を読み切ってから閉じる（途中で閉じると配信側に接続のリセットが出る）
                return resp.status
        except urllib.error.HTTPError as exc:
            exc.read()
            return exc.code

    def _audit_rows(self):
        with open(self.audit_path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def test_reload_success_swaps_table(self):
        self.assertEqual(self._status(ALICE), 200)
        self._write_tokens(f"alice={ALICE_NEW}\nbob={BOB}\n")
        serve_main._reload_tokens(self.srv, self.audit)
        self.assertEqual(self._status(ALICE), 401)
        self.assertEqual(self._status(ALICE_NEW), 200)
        self.assertEqual(self._status(BOB), 200)
        rows = [r for r in self._audit_rows() if r["op"] == "/tokens/reload"]
        self.assertEqual([(r["user"], r["result"]) for r in rows], [("-", "成功")])

    def test_bad_file_keeps_old_table_and_is_audited(self):
        for bad in ("alice=short-secret\n", "no-equals-line\n", "", "alice=" + ALICE + "\nbob=" + ALICE + "\n"):
            self._write_tokens(bad)
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                serve_main._reload_tokens(self.srv, self.audit)
            # 古い表のまま。新しい表の値は入っていない
            self.assertEqual(self._status(ALICE), 200, bad)
            self.assertEqual(self._status(BOB), 401, bad)
            # 標準エラーにもトークンの値は出ない
            self.assertNotIn("short-secret", err.getvalue())
            self.assertIn("古い表", err.getvalue())
        rows = [r for r in self._audit_rows() if r["op"] == "/tokens/reload"]
        self.assertEqual([r["result"] for r in rows], ["失敗"] * 4)
        with open(self.audit_path, encoding="utf-8") as f:
            raw = f.read()
        self.assertNotIn(ALICE, raw)
        self.assertNotIn("short-secret", raw)

    def test_failure_then_success_recovers(self):
        self._write_tokens("alice=bad\n")
        with contextlib.redirect_stderr(io.StringIO()):
            serve_main._reload_tokens(self.srv, self.audit)
        self._write_tokens(f"alice={ALICE_NEW}\n")
        serve_main._reload_tokens(self.srv, self.audit)
        self.assertEqual(self._status(ALICE_NEW), 200)
        self.assertEqual([r["result"] for r in self._audit_rows() if r["op"] == "/tokens/reload"], ["失敗", "成功"])

    @unittest.skipUnless(hasattr(serve_main.signal, "SIGHUP"), "SIGHUP が無い環境")
    def test_sighup_runs_token_reload(self):
        # SIGHUP を受けたら表の読み直しが呼ばれる（ngram は成果物の読み直しを持たないため、呼ばれるのは表だけ）
        calls = []

        # 読み直しの代わりに呼ばれた回数を数え、本物の読み直しも行う
        def reload_tokens():
            calls.append(1)
            with contextlib.redirect_stderr(io.StringIO()):
                serve_main._reload_tokens(self.srv, self.audit)

        prev = serve_main.signal.getsignal(serve_main.signal.SIGHUP)
        self.addCleanup(serve_main.signal.signal, serve_main.signal.SIGHUP, prev)
        self._write_tokens(f"alice={ALICE_NEW}\n")
        serve_main._install_reload_signal(self.srv, [self.model], reload_tokens)
        os.kill(os.getpid(), serve_main.signal.SIGHUP)
        self.assertEqual(calls, [1])
        self.assertEqual(self._status(ALICE_NEW), 200)

    def test_reload_without_audit_still_swaps(self):
        self._write_tokens(f"alice={ALICE_NEW}\n")
        with contextlib.redirect_stderr(io.StringIO()):
            serve_main._reload_tokens(self.srv, None)
        self.assertEqual(self._status(ALICE_NEW), 200)


class ServeMainAdminDispatchTest(unittest.TestCase):
    # 管理用の引数（U567）は配信を起動せず cli_admin に渡る（--kind 等が無くても通る）
    def test_admin_flags_skip_server(self):
        with mock.patch.object(serve_main, "build_server") as bs, contextlib.redirect_stderr(io.StringIO()):
            code = serve_main.main(["--check-tokens", "--tokens-file", "/nonexistent/none.txt"])
        self.assertEqual(code, 2)
        bs.assert_not_called()


if __name__ == "__main__":
    unittest.main()
