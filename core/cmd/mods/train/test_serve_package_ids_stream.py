#!/usr/bin/env python3
# ids（HF の語彙）の会話モデルを POST /package の段階応答（stream: true）で返せること、応答の tokens が tokenizer の実測になることの試験（U552・U580）。
# {"責務":{"ServePackageIdsStreamTest":"ids の成果物の段階応答が通ること・行の連結が通常の応答と一致すること・応答の token 数が実測（token_source）になること"},
#  "処理":["語彙 300 の ids 成果物（tokenizer.json 付き）を一時フォルダに作り、パッケージにして配信する","stream: true の応答を読み、通常の応答の text と連結を比べる","通常の応答の tokens が tokenizer で数えた値で token_source が tokenizer であることを見る"],
#  "副作用":{"ファイル":"一時フォルダに書く（終了時に消える）"}}
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hf_tokenizer  # noqa: E402
import package  # noqa: E402
import serve_package  # noqa: E402
import trainer  # noqa: E402

CFG = {"format": "open-llm-learner.language-model", "arch": "transformer", "d_model": 16, "n_layer": 1,
       "n_head": 2, "context": 32, "vocab_size": 300, "vocab_merges": 0, "pre_tokenizer": "none",
       "tokenizer": "ids"}


def _tokenizer_json():
    # {"責務":{"_tokenizer_json":"256 のバイトの語彙に統合を二つ足した BPE の tokenizer.json の辞書を作る"},"戻り値":{"data":"辞書"}}
    vocab = {f"<0x{b:02X}>": b for b in range(256)}
    a, b, c = "<0x61>", "<0x62>", "<0x63>"
    vocab[a + b] = 256
    vocab[a + b + c] = 257
    return {"model": {"type": "BPE", "vocab": vocab, "merges": [f"{a} {b}", f"{a + b} {c}"]}}


class ServePackageIdsStreamTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"ids の成果物をパッケージにして、ループバックで配信する"},"副作用":{"通信":"ループバックの一時サーバー"}}
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        conv = root / "ids"
        conv.mkdir()
        torch.manual_seed(0)
        torch.save(trainer.make_model(dict(CFG)).state_dict(), conv / "model.pt")
        (conv / "config.json").write_text(json.dumps(CFG), encoding="utf-8")
        (conv / "tokenizer.json").write_text(json.dumps(_tokenizer_json()), encoding="utf-8")
        pkg = root / "pkg"
        package.package_build({"out_dir": str(pkg), "roles": {"conversation": str(conv)}})
        cls.server = serve_package.start_package(str(pkg), port=0)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        # {"責務":{"tearDownClass":"サーバーを止め、一時フォルダを消す"}}
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def _post(self, body):
        # {"責務":{"_post":"POST /package を送り、(状態, 本文の文字列) を返す"},"引数":{"body":"要求の辞書"},"戻り値":"(状態, str)"}
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/package", data=json.dumps(body).encode("utf-8"),
                                     method="POST", headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8")

    def test_ids_stream_matches_plain_response(self):
        # {"責務":{"test_ids_stream_matches_plain_response":"ids の成果物の段階応答が 200 で通り、行を連結すると通常の応答の続きと一致する"}}
        body = {"text": "abc", "max_new_tokens": 6, "temperature": 0, "seed": 1}
        status, raw = self._post(dict(body, stream=True))
        self.assertEqual(status, 200, raw)
        lines = [json.loads(x) for x in raw.splitlines()]
        self.assertTrue(lines[-1].get("done"))
        streamed = "".join(x["text"] for x in lines[:-1])
        status, raw = self._post(body)
        self.assertEqual(status, 200, raw)
        self.assertEqual(json.loads(raw)["text"], streamed)

    def test_plain_response_tokens_are_measured(self):
        # {"責務":{"test_plain_response_tokens_are_measured":"応答の tokens が tokenizer の実測で、token_source が tokenizer になる"}}
        status, raw = self._post({"text": "abc", "max_new_tokens": 6, "temperature": 0, "seed": 1})
        self.assertEqual(status, 200, raw)
        doc = json.loads(raw)
        tok = hf_tokenizer.load(str(Path(self.tmp.name) / "ids" / "tokenizer.json"))
        self.assertEqual(doc["tokens"], len(tok.encode(doc["text"])))
        self.assertEqual(doc["token_source"], "tokenizer")


if __name__ == "__main__":
    unittest.main()
