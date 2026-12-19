#!/usr/bin/env python3
# 段階応答（NDJSON）を、実際に起動した serve_package の HTTP サーバーで試験する（Z115）。偽の応答器ではなく、ループバックの一時サーバーで断片が順に届き done で終わることを確かめる。
# {"責務":{"PackageStreamServerTest":"実サーバーの段階応答が NDJSON の断片と done の行で届くこと、連結が通常の応答と一致すること、停止後に接続を受けないこと"},"処理":["N-gram の会話モデルを一時フォルダに作り、127.0.0.1 の空きポートでサーバーを起動する","stream: true で POST し、応答を行ごとに読んで断片と done を確かめる","通常の応答と断片の連結を比べ、最後にサーバーを止める"],"副作用":{"通信":"127.0.0.1 のループバックだけ。外部のネットワークは使わない","ファイル":"一時フォルダに書く（終了時に消える）"}}
import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ngram  # noqa: E402
import package  # noqa: E402
import serve_package  # noqa: E402


class PackageStreamServerTest(unittest.TestCase):
    # {"責務":{"PackageStreamServerTest":"実サーバーの段階応答（NDJSON）の試験"},"処理":["setUpClass で成果物を作り、サーバーを一度だけ起動する","tearDownClass でサーバーを止め、一時フォルダを消す"],"引数":[],"戻り値":[],"副作用":{"通信":"ループバックの一時サーバー","ファイル":"一時フォルダ"}}

    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"N-gram の会話モデルをパッケージにして、127.0.0.1 の空きポートで配信する"},"引数":[],"戻り値":[],"副作用":{"通信":"ループバックの一時サーバー","ファイル":"一時フォルダ"}}
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        corpus = root / "corpus.txt"
        corpus.write_text("the team scored a goal\nthe player won the match\nadd salt to the hot pan\n" * 30, encoding="utf-8")
        ngram_dir = root / "conv_ngram"
        ngram.ngram_train({"dataset": str(corpus), "out_dir": str(ngram_dir), "order": 3, "k": 0.1})
        cls.pkg = root / "pkg"
        package.package_build({"out_dir": str(cls.pkg), "roles": {"conversation": str(ngram_dir)}})
        cls.server = serve_package.start_package(str(cls.pkg), host="127.0.0.1", port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        # {"責務":{"tearDownClass":"サーバーを必ず止め、スレッドの終了を待ち、一時フォルダを消す"},"引数":[],"戻り値":[],"副作用":{"通信":"サーバーを閉じる","ファイル":"一時フォルダを消す"}}
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=10)
        cls.tmp.cleanup()

    def _post(self, body):
        # {"責務":{"_post":"POST /package を送り、応答の状態と本文の生の文字列を返す"},"引数":{"body":"要求の辞書"},"戻り値":{"status":"HTTP の状態","ctype":"Content-Type","raw":"本文の文字列"},"エラー":"通信の失敗は urllib の例外"}
        # 本文は読み切ってから返す。断片は一行ずつ書かれ、最後の行が done になる
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/package", data=json.dumps(body).encode("utf-8"),
                                     method="POST", headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return {"status": r.status, "ctype": r.headers.get("Content-Type", ""), "raw": r.read().decode("utf-8")}

    def test_stream_arrives_as_ndjson_pieces_ending_with_done(self):
        # {"責務":{"test_stream_arrives_as_ndjson_pieces_ending_with_done":"断片の行が届き、最後が done で、pieces が断片の数と一致することを確かめる"},"引数":[],"戻り値":[],"エラー":"確かめられない時は AssertionError"}
        res = self._post({"kind": "text", "text": "the team", "max_new_tokens": 12, "temperature": 0, "seed": 0, "stream": True})
        self.assertEqual(res["status"], 200)
        self.assertIn("application/x-ndjson", res["ctype"])
        lines = [ln for ln in res["raw"].split("\n") if ln]  # 空行は除く
        self.assertGreaterEqual(len(lines), 2)
        docs = [json.loads(ln) for ln in lines]  # 各行は単独の JSON
        for doc in docs[:-1]:
            self.assertIsInstance(doc.get("text"), str)
        self.assertEqual(docs[-1], {"done": True, "pieces": len(docs) - 1})

    def test_joined_pieces_match_plain_reply(self):
        # {"責務":{"test_joined_pieces_match_plain_reply":"断片を連結した文字列が、同じ要求の通常の応答の text と一致することを確かめる"},"引数":[],"戻り値":[],"エラー":"一致しない時は AssertionError"}
        req = {"kind": "text", "text": "the team", "max_new_tokens": 12, "temperature": 0.8, "seed": 3}
        res = self._post(dict(req, stream=True))
        lines = [json.loads(ln) for ln in res["raw"].split("\n") if ln]
        joined = "".join(doc["text"] for doc in lines[:-1])  # 最後の done の行は除く
        whole = json.loads(self._post(req)["raw"])["text"]
        self.assertEqual(joined, whole)

    def test_stopped_server_refuses_connections(self):
        # {"責務":{"test_stopped_server_refuses_connections":"別に起動したサーバーを止めた後、接続が拒まれることを確かめる"},"引数":[],"戻り値":[],"エラー":"止まらない時は AssertionError"}
        server = serve_package.start_package(str(self.pkg), host="127.0.0.1", port=0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        server.shutdown()  # 停止（後始末を必ず行う）
        server.server_close()
        thread.join(timeout=10)
        self.assertFalse(thread.is_alive())
        req = urllib.request.Request(f"http://127.0.0.1:{port}/package", data=b"{}", method="POST")
        with self.assertRaises(OSError):
            urllib.request.urlopen(req, timeout=5)


if __name__ == "__main__":
    unittest.main()
