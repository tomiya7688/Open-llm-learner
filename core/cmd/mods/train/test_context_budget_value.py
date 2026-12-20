# 配信の文脈の予算の値（W14）を GET /v1/models で返す試験。設定あり（2048）と設定なし（None）の両方を確かめる。
# {"責務":{"module":"budget_fields の形と、GET /v1/models が予算の項目を足して返すこと（既存の項目は変えない）を試験する"},
#  "処理":["budget_fields が None と整数をそのまま入れることを確かめる","ngram の成果物で配信を立て、設定なし（None）の応答に null が入ることを確かめる","CONTEXT_BUDGET_TOKENS を 2048 に変えた応答にその値が入ることを確かめる","object と data の項目が従来どおりであることを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダとループバックのポートを使う"}
import json
import os
import tempfile
import threading
import unittest
import urllib.request
from unittest import mock

import ngram
import serve_main
import serve_openai

TOKEN = "t" * 32


class ContextBudgetValueTest(unittest.TestCase):
    # {"責務":{"ContextBudgetValueTest":"文脈の予算の値を GET /v1/models で返すことの試験"},"引数":{},"戻り値":{},"副作用":{}}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabc\n")
        cls.model = os.path.join(cls.tmp.name, "mymodel")
        ngram.ngram_train({"dataset": data, "out_dir": cls.model, "order": 3})
        cls.srv = serve_main.build_server("ngram", cls.model, token=TOKEN)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def get_models(self):
        # {"責務":{"get_models":"認証付きで GET /v1/models を呼び、JSON の辞書を返す"},"戻り値":"辞書"}
        req = urllib.request.Request(self.base + "/v1/models", method="GET")
        req.add_header("Authorization", "Bearer " + TOKEN)
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def test_budget_fields_shape(self):
        # 設定なし（None）と設定あり（整数）の項目の形を確かめる
        self.assertEqual(serve_openai.budget_fields(None), {"context_budget_tokens": None})
        self.assertEqual(serve_openai.budget_fields(2048), {"context_budget_tokens": 2048})

    def test_models_without_setting_returns_null(self):
        # 設定なし（既定の None）では項目は null。既存の object と data は従来どおり
        with mock.patch.object(serve_openai, "CONTEXT_BUDGET_TOKENS", None):
            doc = self.get_models()
        self.assertIn("context_budget_tokens", doc)
        self.assertIsNone(doc["context_budget_tokens"])
        self.assertEqual(doc["object"], "list")
        self.assertEqual([m["id"] for m in doc["data"]], ["mymodel"])

    def test_models_with_setting_returns_value(self):
        # 設定あり（2048）では、その値が項目に入る。既存の項目は変わらない
        with mock.patch.object(serve_openai, "CONTEXT_BUDGET_TOKENS", 2048):
            doc = self.get_models()
        self.assertEqual(doc["context_budget_tokens"], 2048)
        self.assertEqual(doc["object"], "list")
        self.assertEqual(doc["data"][0]["owned_by"], "open-llm-learner")


if __name__ == "__main__":
    unittest.main()
