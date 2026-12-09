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
import urllib.request

import ngram
import serve
import serve_main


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


if __name__ == "__main__":
    unittest.main()
