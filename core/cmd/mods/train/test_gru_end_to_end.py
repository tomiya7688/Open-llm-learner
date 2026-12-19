#!/usr/bin/env python3
# gru の会話モデルを、小設定で学習し、パッケージ化し、実際の serve_package の HTTP サーバー（127.0.0.1）で段階応答まで端から端で試験する（Z134）。
# 断片が NDJSON の行として順に届き、最後の行が {"done": true} で終わり、連結が通常の応答と一致することを確かめる。
# 標準ライブラリ unittest と torch のみ。ネットワークは使わず、ループバックと一時フォルダだけを使う。
# {"責務":{"GruEndToEndTest":"gru の学習から配信、段階応答の HTTP 受信まで通し、断片と done と連結を確かめる"},"処理":["一時フォルダで gru を 5 歩学習し、パッケージにする","127.0.0.1 の空きポートで serve_package を起動する","stream: true で POST し、断片と done の行を確かめる","通常の応答と断片の連結を比べ、最後にサーバーを止め一時フォルダを消す"],"副作用":{"通信":"127.0.0.1 のループバックだけ","ファイル":"一時フォルダに書き、終了時に消す"}}
import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import package  # noqa: E402
import serve_package  # noqa: E402
import trainer  # noqa: E402

# 小さな設定。試験が速く終わるよう、学習の既定を差し替える
SMALL_CFG = {
    "arch": "gru",
    "d_model": 16,
    "n_layer": 1,
    "steps": 5,
    "context": 16,
    "batch_size": 4,
    "lr": 0.01,
    "seed": 0,
    "device": "cpu",
    "method": "adamw",
}


# {"責務":{"stop_server":"起動したサーバーを止め、スレッドの終了を待つ"},"引数":{"server":"serve_package が返した HTTP サーバー","thread":"serve_forever を動かしているスレッド"},"戻り値":{},"副作用":{"通信":"サーバーを閉じる"},"エラー":"止められなくても例外は上げず、待ちは時間で打ち切る"}
def stop_server(server, thread):
    # 後始末として必ず呼ぶ。停止の要求の後、サーバーを閉じ、スレッドの終了を待つ
    server.shutdown()
    server.server_close()
    thread.join(timeout=10)


# {"責務":{"GruEndToEndTest":"gru の会話モデルを学習し、実サーバーの段階応答で断片と done と連結を確かめる"},"処理":["setUpClass で学習・パッケージ化・サーバー起動を行う","各試験は POST で段階応答を受け、行ごとに検査する","tearDownClass は行わず、addClassCleanup でサーバー停止と一時フォルダ削除を必ず行う"],"引数":{},"戻り値":{},"副作用":{"通信":"ループバックの一時サーバー","ファイル":"一時フォルダ"}}
class GruEndToEndTest(unittest.TestCase):

    # {"責務":{"setUpClass":"小さな gru を学習し、パッケージにして、127.0.0.1 の空きポートで配信する"},"処理":["一時フォルダに学習用のテキストを書く","SMALL_CFG で gru を 5 歩学習する","パッケージを作り、serve_package を起動する","後始末（サーバー停止・一時フォルダ削除）を登録する"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ","通信":"ループバックのサーバー"},"エラー":"途中で失敗しても、登録した後始末は実行される"}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)  # 後始末は失敗時も必ず動く
        root = Path(cls.tmp.name)
        corpus = root / "corpus.txt"
        corpus.write_text("the team scored a goal\nthe player won the match\nadd salt to the hot pan\n" * 30,
                          encoding="utf-8")
        model_dir = root / "conv_gru"
        trainer.train(dict(SMALL_CFG, dataset=str(corpus), out_dir=str(model_dir)))
        cls.pkg = root / "pkg_gru"
        package.package_build({"out_dir": str(cls.pkg), "roles": {"conversation": str(model_dir)}})
        cls.server = serve_package.start_package(str(cls.pkg), host="127.0.0.1", port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.addClassCleanup(stop_server, cls.server, cls.thread)  # サーバーは必ず止める

    # {"責務":{"_post":"POST /package を送り、応答の状態・Content-Type・本文の生の文字列を返す"},"引数":{"body":"要求の辞書"},"戻り値":{"status":"HTTP の状態","ctype":"Content-Type","raw":"本文の文字列"},"副作用":{"通信":"127.0.0.1 へ POST"},"エラー":"通信の失敗は urllib の例外"}
    def _post(self, body):
        # 本文は読み切ってから返す。段階応答の断片は一行ずつ書かれ、最後の行が done になる
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/package", data=json.dumps(body).encode("utf-8"),
                                     method="POST", headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return {"status": r.status, "ctype": r.headers.get("Content-Type", ""), "raw": r.read().decode("utf-8")}

    # {"責務":{"test_stream_arrives_as_ndjson_pieces_ending_with_done":"段階応答の断片が NDJSON で届き、最後が done で、pieces が断片の数と一致することを確かめる"},"処理":["stream: true で POST する","状態・Content-Type を確かめる","各行が JSON で、最後の行が done と断片の数であることを確かめる"],"引数":{},"戻り値":{},"エラー":"確かめられない時は AssertionError"}
    def test_stream_arrives_as_ndjson_pieces_ending_with_done(self):
        res = self._post({"kind": "text", "text": "the team", "max_new_tokens": 12, "temperature": 0, "seed": 0, "stream": True})
        self.assertEqual(res["status"], 200)
        self.assertIn("application/x-ndjson", res["ctype"])
        lines = [ln for ln in res["raw"].split("\n") if ln]  # 空行は除く
        self.assertGreaterEqual(len(lines), 2, msg="断片と done の行が揃っていない")
        docs = [json.loads(ln) for ln in lines]  # 各行は単独の JSON
        for doc in docs[:-1]:
            self.assertIsInstance(doc.get("text"), str, msg="断片の text が文字列ではない")
        self.assertEqual(docs[-1], {"done": True, "pieces": len(docs) - 1})

    # {"責務":{"test_joined_pieces_match_plain_reply":"断片を連結した文字列が、同じ要求の通常の応答の text と一致することを確かめる"},"処理":["stream: true で断片を集め、連結する","同じ要求を通常の応答で受け、text を取り出す","両者が一致することを確かめる"],"引数":{},"戻り値":{},"エラー":"一致しない時は AssertionError"}
    def test_joined_pieces_match_plain_reply(self):
        req = {"kind": "text", "text": "the team", "max_new_tokens": 12, "temperature": 0.8, "seed": 3}
        res = self._post(dict(req, stream=True))
        lines = [json.loads(ln) for ln in res["raw"].split("\n") if ln]
        joined = "".join(doc["text"] for doc in lines[:-1])  # 最後の done の行は除く
        whole = json.loads(self._post(req)["raw"])["text"]
        self.assertNotEqual(joined.strip(), "", msg="段階応答の連結が空")
        self.assertEqual(joined, whole)


if __name__ == "__main__":
    unittest.main()
