# 成果物ごとの機能（capabilities の per_model と model 指定。U501）の試験。
# {"責務":{"module":"成果物ごとの機能が一度に返ること、model 指定で他の成果物が変わらないこと、未知の名前の拒否を、実サーバーで確かめる"},"引数":{},"戻り値":{}}
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

import img2txt
import ngram
import package
import serve_package


# {"責務":{"_send":"POST /package を送り、状態コードと JSON を返す"},"引数":{"port":"ポート","body":"要求の辞書"},"戻り値":"(状態コード, 応答の辞書)"}
def _send(port, body):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/package", data=json.dumps(body).encode("utf-8"),
                                 method="POST", headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


class CapabilitiesPerModelTest(unittest.TestCase):
    # alpha は会話だけ、beta は会話と画像説明を持つ二つの成果物を配信する

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = cls.tmp.name
        corpus = os.path.join(root, "corpus.txt")
        with open(corpus, "w", encoding="utf-8") as f:
            f.write("the team scored a goal\nthe player won the match\n")
        conv = os.path.join(root, "conv")
        ngram.ngram_train({"dataset": corpus, "out_dir": conv, "order": 3, "k": 0.1})
        cap = os.path.join(root, "cap.json")
        with open(cap, "w", encoding="utf-8") as f:
            json.dump([{"pixels": [[0] * 8] * 8, "text": "dark"}, {"pixels": [[255] * 8] * 8, "text": "light"}], f)
        desc = os.path.join(root, "desc")
        img2txt.img2txt_train({"dataset": cap, "out_dir": desc, "d_model": 16, "steps": 1, "seed": 0})
        alpha = os.path.join(root, "alpha")
        beta = os.path.join(root, "beta")
        package.package_build({"out_dir": alpha, "roles": {"conversation": conv}})
        package.package_build({"out_dir": beta, "roles": {"conversation": conv, "image_describe": desc}})
        cls.server = serve_package.start_package([alpha, beta], port=0)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def test_per_model_returns_each_package_features(self):
        # 成果物ごとの機能が一度に返る
        status, doc = _send(self.port, {"kind": "capabilities"})
        self.assertEqual(status, 200)
        self.assertEqual(list(doc["per_model"]), ["alpha", "beta"])
        self.assertFalse(doc["per_model"]["alpha"]["image_describe"])
        self.assertTrue(doc["per_model"]["beta"]["image_describe"])

    def test_no_model_keeps_first_package_top_level(self):
        # model が無い時は従来どおり先頭の成果物の機能がトップに出る
        _, doc = _send(self.port, {"kind": "capabilities"})
        self.assertFalse(doc["image_describe"])

    def test_model_selects_top_level_without_changing_others(self):
        # model 指定でトップは beta の機能になり、per_model（他の成果物）は変わらない
        _, base = _send(self.port, {"kind": "capabilities"})
        status, doc = _send(self.port, {"kind": "capabilities", "model": "beta"})
        self.assertEqual(status, 200)
        self.assertTrue(doc["image_describe"])
        self.assertEqual(doc["per_model"], base["per_model"])
        self.assertEqual(doc["models"], base["models"])

    def test_unknown_or_non_string_model_is_400(self):
        # 未知の名前・文字列でない model は 400
        for model in ["gamma", 3, None]:
            status, doc = _send(self.port, {"kind": "capabilities", "model": model})
            self.assertEqual(status, 400, model)
            self.assertIn("error", doc)


if __name__ == "__main__":
    unittest.main()
