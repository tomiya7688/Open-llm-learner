# 段階応答（stream）の中断を試験する。クライアントが接続を閉じたら、サーバー側の生成が止まることを確かめる（Z114）。
# {"責務":{"test_package_stream_abort":"serve_package の段階応答で、切断後に生成の generator が閉じられ、以後の片を作らないことを試験する"},
#  "処理":["生成の代わりの generator を差し込み、途中で止められるようにする","HTTP の要求を実サーバーに送り、一片を読んだ後に接続を閉じる","generator が閉じられ、切断の後の片を作っていないことを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"スレッド":"配信サーバーを一回の要求だけ処理する別スレッドを立てる"}}
import json
import socket
import threading
import unittest
from unittest import mock

import serve_package


# {"責務":{"_start_once":"配信サーバーを立て、要求を一回だけ処理するスレッドを始める"},
#  "処理":["ループバックの空きポートで HTTPServer を作る","handle_request を別スレッドで一回だけ呼ぶ"],
#  "引数":{"stream_fn":"_package_stream の代わりの生成器関数"},
#  "戻り値":{"server":"HTTPServer","thread":"処理スレッド"},
#  "副作用":{"スレッド":"一回の要求の処理の後に終わる"}}
def _start_once(stream_fn):
    # 差し込みは要求の処理が終わるまで有効にする（停止は呼び出し側が行う）
    patcher = mock.patch.object(serve_package, "_package_stream", new=stream_fn)
    patcher.start()
    server = serve_package.start_package("pkg")
    thread = threading.Thread(target=server.handle_request, daemon=True)
    thread.start()
    return server, thread, patcher


# {"責務":{"_post_stream":"段階応答の要求（stream を true）を送り、応答の本文を読めるファイルを返す"},
#  "処理":["要求の本文を JSON にして、POST /package として送る","応答の読み口（rfile）を返す"],
#  "引数":{"port":"配信サーバーのポート"},
#  "戻り値":{"sock":"接続のソケット","rfile":"応答を読む口"},
#  "副作用":{"ネットワーク":"ループバックへ接続する"}}
def _post_stream(port):
    sock = socket.create_connection(("127.0.0.1", port), timeout=5)
    body = json.dumps({"kind": "text", "text": "試験", "stream": True}).encode("utf-8")
    head = (
        "POST /package HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/json\r\n"
        "Content-Length: %d\r\nConnection: close\r\n\r\n" % len(body)
    ).encode("ascii")
    sock.sendall(head + body)
    return sock, sock.makefile("rb")


# {"責務":{"_read_head":"応答の状態行と見出しを読み、状態の数字を返す"},
#  "処理":["状態行の数字を取る","空行が来るまで見出しを読み捨てる"],
#  "引数":{"rfile":"応答の読み口"},"戻り値":{"status":"HTTP の状態の数字"},
#  "副作用":{"ネットワーク":"応答の見出しを読む"}}
def _read_head(rfile):
    status = int(rfile.readline().split()[1])
    while rfile.readline() not in (b"\r\n", b"\n", b""):
        pass
    return status


class StreamAbortTest(unittest.TestCase):
    # {"責務":{"setUp":"成果物の読込みを空の辞書に差し替え、実ファイルなしで配信を立てられるようにする"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"なし"}}
    def setUp(self):
        patcher = mock.patch.object(serve_package.package, "_load", return_value={})
        patcher.start()
        self.addCleanup(patcher.stop)

    # {"責務":{"test_disconnect_stops_generation":"途中の一片の後で接続を閉じると、生成の generator が閉じられ、以後の片を作らない"},
    #  "処理":["二片目の前で止まる generator を用意する","一片目を読んだ後に接続を閉じ、generator を進める","配信のスレッドが終わり、generator が閉じられ、三片目以降を作っていないことを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{"スレッド":"配信の処理を一回行う"}}
    def test_disconnect_stops_generation(self):
        gate = threading.Event()
        state = {"yielded": 0, "closed": False}

        # 十片を作る generator。二片目の前で門（gate）を待つ
        def fake_stream(req):
            try:
                for i in range(10):
                    if i == 1:
                        gate.wait(5)
                    state["yielded"] += 1
                    yield "p%d" % i
            finally:
                state["closed"] = True

        server, thread, patcher = _start_once(fake_stream)
        self.addCleanup(patcher.stop)
        self.addCleanup(server.server_close)
        sock, rfile = _post_stream(server.server_address[1])
        try:
            self.assertEqual(_read_head(rfile), 200)
            self.assertEqual(json.loads(rfile.readline()), {"text": "p0"})
            # 接続を閉じてから門を開け、切断の後の一片を作らせる
            rfile.close()
            sock.close()
            gate.set()
            thread.join(5)
            self.assertFalse(thread.is_alive(), "配信の処理が終わっていません")
        finally:
            gate.set()
            rfile.close()
            sock.close()
        self.assertTrue(state["closed"], "切断後に generator が閉じられていません")
        # 一片目と、切断の後に作られた二片目だけ。三片目以降は作られていない
        self.assertEqual(state["yielded"], 2)

    # {"責務":{"test_normal_stream_completes":"切断がなければ、全ての片を NDJSON で返し、最後に done の行を書く（対照の試験）"},
    #  "処理":["三片の generator を差し込み、最後まで読む","片の行と done の行（pieces=3）を確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{"スレッド":"配信の処理を一回行う"}}
    def test_normal_stream_completes(self):
        def fake_stream(req):
            yield from ["a", "b", "c"]

        server, thread, patcher = _start_once(fake_stream)
        self.addCleanup(patcher.stop)
        self.addCleanup(server.server_close)
        sock, rfile = _post_stream(server.server_address[1])
        try:
            self.assertEqual(_read_head(rfile), 200)
            lines = []
            while True:
                line = rfile.readline()
                if not line:
                    break
                lines.append(json.loads(line))
            thread.join(5)
        finally:
            rfile.close()
            sock.close()
        self.assertEqual(lines[:-1], [{"text": "a"}, {"text": "b"}, {"text": "c"}])
        self.assertEqual(lines[-1], {"done": True, "pieces": 3})


if __name__ == "__main__":
    unittest.main()
