#!/usr/bin/env python3
# クライアントの切断で、配信側の生成を中断する仕組みの試験（U530）。
# {"責務":{"ServeDisconnectTest":"切断の検知（client_gone）と、段階応答の途中で接続を閉じた時に生成が止まることを確かめる"},
#  "処理":["ソケット対で client_gone が、続いている間は偽・相手が閉じたら真になることを確かめる","生成を遅い generator に差し替え、段階応答の途中でクライアントが閉じると generator が閉じられ、残りを作らないことを確かめる","N-gram の /generate でも、切断の後に枠が返り、次の要求を受けられることを確かめる"],
#  "副作用":{"通信":"ループバックの一時サーバー","ファイル":"一時フォルダに書く（終了時に消える）"}}
import json
import socket
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

import ngram
import package
import serve
import serve_common
import serve_package

TOTAL = 400  # 遅い generator が作る片の数（全部作ると約 8 秒かかる）


class ClientGoneTest(unittest.TestCase):
    # {"責務":{"ClientGoneTest":"client_gone の単体の試験"},"処理":["socketpair で相手の閉じ方を作る"],"引数":[],"戻り値":[],"副作用":[]}

    def test_open_then_closed(self):
        a, b = socket.socketpair()
        try:
            self.assertFalse(serve_common.client_gone(a))  # 何も来ていない間は続いている
            b.sendall(b"x")
            self.assertFalse(serve_common.client_gone(a))  # データがあるのは切断ではない
            self.assertEqual(a.recv(1), b"x")  # 覗いただけで消費していない
            b.close()
            self.assertTrue(serve_common.client_gone(a))
        finally:
            a.close()

    def test_closed_socket_is_gone(self):
        a, b = socket.socketpair()
        b.close()
        a.close()
        self.assertTrue(serve_common.client_gone(a))  # 自分が閉じた後も切れた扱い（例外にしない）


class DisconnectAbortTest(unittest.TestCase):
    # {"責務":{"DisconnectAbortTest":"切断で生成が止まることの HTTP の試験"},"処理":["一つの実サーバーを全試験で共有する"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        corpus = root / "corpus.txt"
        corpus.write_text(("the team scored a goal\nthe player won the match\n") * 30, encoding="utf-8")
        conv = root / "conv"
        ngram.ngram_train({"dataset": str(corpus), "out_dir": str(conv), "order": 3, "k": 0.1})
        pkg = root / "pkg"
        package.package_build({"out_dir": str(pkg), "roles": {"conversation": str(conv)}})
        cls.conv = str(conv)
        cls.server = serve_package.start_package(str(pkg), port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    # {"責務":{"_post_and_close"():"POST を送り、最初の一行を読んでから接続を閉じる"},"引数":{"port":"ポート","path":"パス","body":"要求の辞書"},"戻り値":"最初の一行（バイト列）","副作用":"通信"}
    def _post_and_close(self, port, path, body):
        data = json.dumps(body).encode("utf-8")
        sock = socket.create_connection(("127.0.0.1", port), timeout=5)
        head = (f"POST {path} HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\n"
                f"Content-Length: {len(data)}\r\n\r\n").encode("ascii")
        sock.sendall(head + data)
        buf = b""
        while b'{"text"' not in buf and b'"i"' not in buf:
            chunk = sock.recv(4096)
            if not chunk:
                break
            buf += chunk
        sock.close()
        return buf

    # {"責務":{"_wait"():"条件が真になるまで短く待つ"},"引数":{"cond":"真偽を返す関数","limit":"最大の秒数"},"戻り値":"真になれば True","副作用":"待つだけ"}
    def _wait(self, cond, limit=4.0):
        end = time.time() + limit
        while time.time() < end:
            if cond():
                return True
            time.sleep(0.02)
        return cond()

    def test_stream_stops_generating_after_disconnect(self):
        state = {"made": 0, "closed": False}

        def slow(req):
            try:
                for i in range(TOTAL):
                    state["made"] += 1
                    yield f"p{i} "
                    time.sleep(0.02)
            finally:
                state["closed"] = True  # generator が閉じられた（中断された）印

        with mock.patch.object(package, "package_stream", slow):
            first = self._post_and_close(self.port, "/package", {"kind": "text", "text": "hi", "stream": True})
        self.assertIn(b"p0", first)
        self.assertTrue(self._wait(lambda: state["closed"]), "切断の後も生成が続いています")
        self.assertLess(state["made"], TOTAL)

    def test_slot_is_released_after_disconnect(self):
        def slow(req):
            for i in range(TOTAL):
                yield f"p{i} "
                time.sleep(0.02)

        with mock.patch.object(package, "package_stream", slow):
            self._post_and_close(self.port, "/package", {"kind": "text", "text": "hi", "stream": True})
        # 枠が返れば、次の通常の要求が 429 にならず受け付けられる
        ok = self._wait(lambda: self._status(self.port) == 200)
        self.assertTrue(ok, "切断の後も生成の枠が返りません")

    # {"責務":{"_status"():"通常の capabilities 要求の状態コードを返す"},"引数":{"port":"ポート"},"戻り値":"HTTP の状態コード","副作用":"通信"}
    def _status(self, port):
        data = json.dumps({"kind": "capabilities"}).encode("utf-8")
        sock = socket.create_connection(("127.0.0.1", port), timeout=5)
        try:
            sock.sendall((f"POST /package HTTP/1.1\r\nHost: x\r\nContent-Length: {len(data)}\r\n"
                          "Connection: close\r\n\r\n").encode("ascii") + data)
            line = sock.makefile("rb").readline()
            return int(line.split()[1])
        finally:
            sock.close()

    def test_ngram_generate_stops_after_disconnect(self):
        state = {"closed": False}
        real = ngram.generate_iter

        def slow(*args, **kwargs):
            try:
                for b in real(*args, **kwargs):
                    yield b
                    time.sleep(0.02)
            finally:
                state["closed"] = True

        srv = serve.start(self.conv, port=0)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            with mock.patch.object(ngram, "generate_iter", slow):
                first = self._post_and_close(port, "/generate", {"model_dir": self.conv, "prompt": "the", "max_new_tokens": 400})
                self.assertIn(b'"byte"', first)
                self.assertTrue(self._wait(lambda: state["closed"]), "切断の後も生成が続いています")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
