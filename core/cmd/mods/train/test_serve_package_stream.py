#!/usr/bin/env python3
# POST /package の段階応答（stream: true）の試験。NDJSON の行を連結すると通常の応答と一致し、誤りは応答の前に 400 で返ることを確かめる。
# {"責務":{"ServePackageStreamTest":"段階応答の NDJSON と、誤った要求の拒否を、ループバックの実サーバーで確かめる"},
#  "処理":["N-gram の会話モデルのパッケージを一時フォルダに作り、ループバックで配信する","stream: true の応答の行を連結し、通常の応答の text と比べる",
#    "stream が真偽値でない・text 以外の種類は 400 になることを確かめる"],
#  "副作用":{"ファイル":"一時フォルダに書く（終了時に消える）"}}
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

import ngram
import package
import serve_package


class ServePackageStreamTest(unittest.TestCase):
    # {"責務":{"ServePackageStreamTest":"段階応答の HTTP の試験"},"処理":["一つの実サーバーを全試験で共有する"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"パッケージを作り、ループバックの配信を始める"},"引数":[],"戻り値":[],"副作用":{"通信":"ループバックの一時サーバー"}}
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        corpus = root / "corpus.txt"
        corpus.write_text(("the team scored a goal\nthe player won the match\n") * 30, encoding="utf-8")
        conv = root / "conv"
        ngram.ngram_train({"dataset": str(corpus), "out_dir": str(conv), "order": 3, "k": 0.1})
        pkg = root / "pkg"
        package.package_build({"out_dir": str(pkg), "roles": {"conversation": str(conv)}})
        cls.server = serve_package.start_package(str(pkg), port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        # {"責務":{"tearDownClass":"サーバーを止め、一時フォルダを消す"},"引数":[],"戻り値":[]}
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def _post(self, body):
        # {"責務":{"_post":"POST /package を送り、(状態, 本文の生のバイト列) を返す"},"引数":{"body":"要求の辞書"},"戻り値":"(状態, bytes)"}
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/package", data=data, method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read()

    def test_stream_lines_join_to_the_whole_reply(self):
        # NDJSON の text を連結すると、通常の応答の text と同じになり、最後は done の行で終わる
        req = {"kind": "text", "text": "the team", "max_new_tokens": 10, "temperature": 0, "seed": 0}
        status, whole = self._post(dict(req))
        self.assertEqual(status, 200)
        whole_text = json.loads(whole)["text"]
        status, raw = self._post(dict(req, stream=True))
        self.assertEqual(status, 200)
        lines = [json.loads(x) for x in raw.decode("utf-8").splitlines() if x.strip()]
        self.assertTrue(lines[-1].get("done"))
        joined = "".join(x["text"] for x in lines[:-1])
        self.assertEqual(joined, whole_text)
        self.assertEqual(lines[-1]["pieces"], len(lines) - 1)

    def test_stream_flag_must_be_boolean(self):
        # stream が真偽値でなければ、応答の前に 400 で拒否する
        status, raw = self._post({"kind": "text", "text": "the team", "stream": "yes"})
        self.assertEqual(status, 400)
        self.assertIn("stream", json.loads(raw)["error"])

    def test_stream_rejects_non_text_kind_before_starting(self):
        # text 以外の種類の段階応答は、応答を始める前に 400 で拒否する
        status, raw = self._post({"kind": "image_describe", "pixels": [[0]], "stream": True})
        self.assertEqual(status, 400)
        self.assertIn("error", json.loads(raw))


if __name__ == "__main__":
    unittest.main()
