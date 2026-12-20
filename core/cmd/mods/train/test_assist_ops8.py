# 用語集の検査と校正の差分の二つの op（W05）の試験。
# 正常系の結果、不正入力で trainer.InputError になること、LEARN_OPS と OPS の両方に名前があり、serve_main の登録で呼べることを確かめる。
# {"責務":{"test_assist_ops8":"二つの op を部品の関数の結果と、学習の要求の許可リスト（LEARN_OPS）と登録（OPS）の両方で確かめる"},
#  "処理":["各 op を正しい要求で呼び、結果の値を確かめる","各 op に不正入力を一件ずつ渡し、trainer.InputError になることを確かめる","LEARN_OPS と OPS の名前の一致を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops8  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402

# 二つの op の名前
NAMES = ("utility_glossary_check", "utility_proofread_diff")


# AssistOps8Test
# {"責務":"二つの op の正常系・不正入力・許可リストと登録の一致を検査する","処理":"各テストが要求を組み、戻り値または例外を確かめる","副作用":"なし","補足":"実行は cd core/cmd/mods/train && python3 -m unittest test_assist_ops8 -q。"}
class AssistOps8Test(unittest.TestCase):

    # 用語がすべて訳されていれば ok が true になり、欠けがあれば missing に組が入ることを確かめる。
    def test_glossary_check_op(self):
        pairs = [{"source": "猫が好きです", "target": "I like cats"}, {"source": "猫が寝ています", "target": "The cat sleeps"}]
        self.assertEqual(
            assist_ops8.utility_glossary_check_op({"pairs": pairs, "glossary": {"猫": "cat"}}),
            {"ok": True, "missing": []},
        )
        pairs2 = [{"source": "猫", "target": "dog"}]
        result = assist_ops8.utility_glossary_check_op({"pairs": pairs2, "glossary": {"猫": "cat"}})
        self.assertFalse(result["ok"])
        self.assertEqual(result["missing"], [{"index": 0, "term": "猫"}])

    # 差分が部品の結果と同じ列で items に入り、同一の文章は空の列になることを確かめる。
    def test_proofread_diff_op(self):
        result = assist_ops8.utility_proofread_diff_op({"original": "猫が好き", "revised": "犬が好き"})
        self.assertEqual(result, {"items": [{"op": "replace", "old": "猫", "new": "犬", "start": 0}]})
        self.assertEqual(assist_ops8.utility_proofread_diff_op({"original": "同じ", "revised": "同じ"}), {"items": []})

    # 型違い・必要な項目の欠け・中身の誤りは、どの op でも trainer.InputError になることを確かめる。
    def test_bad_inputs_raise_input_error(self):
        bad = [
            (assist_ops8.utility_glossary_check_op, {"pairs": "x", "glossary": {}}),
            (assist_ops8.utility_glossary_check_op, {"pairs": [], "glossary": "x"}),
            (assist_ops8.utility_glossary_check_op, {"pairs": [], "glossary": {"": "cat"}}),
            (assist_ops8.utility_glossary_check_op, {"pairs": [{"source": "a"}], "glossary": {"a": "b"}}),
            (assist_ops8.utility_proofread_diff_op, {"original": 1, "revised": "a"}),
            (assist_ops8.utility_proofread_diff_op, {"original": "a"}),
        ]
        for func, req in bad:
            with self.subTest(func=func.__name__, req=req):
                with self.assertRaises(trainer.InputError):
                    func(req)

    # 二つの名前が許可リスト（LEARN_OPS）と登録（OPS）の両方にあり、serve_main の登録で trainer.OPS から呼べることを確かめる。
    def test_registered_in_learn_ops_and_ops(self):
        for name in NAMES:
            self.assertIn(name, serve_main.LEARN_OPS, name)
            self.assertIn(name, assist_ops8.OPS, name)
        self.assertEqual(len(serve_main.LEARN_OPS), len(set(serve_main.LEARN_OPS)))


# AssistOps8ServerTest
# {"責務":"二つの op が学習の要求の入口（POST /ops/<名前>）から呼べ、結果と入力の誤りの 400 が返ることを確かめる","処理":"一時フォルダに N-gram のパッケージを作り、ループバックのサーバーで二つの op を呼ぶ","副作用":"一時フォルダとサーバーを作って片付ける","補足":"test_utility_ops の作り方に合わせる。"}
class AssistOps8ServerTest(unittest.TestCase):

    # 一時フォルダに N-gram のパッケージを作り、サーバーを起こす。
    @classmethod
    def setUpClass(cls):
        import os
        import tempfile
        import threading

        import ngram
        import package

        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabc\n")
        model = os.path.join(cls.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
        cls.pkg = os.path.join(cls.tmp.name, "pkg")
        os.makedirs(cls.pkg)
        package.package_build({"out_dir": cls.pkg, "roles": {"conversation": model}})
        cls.token = "test-token-w05-0123456789"
        cls.srv = serve_main.build_server("package", cls.pkg, "127.0.0.1", 0, token=cls.token)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    # サーバーを止め、一時フォルダを消す。
    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    # /ops/<名前> へ JSON を送り、状態と応答の辞書を返す。
    def post(self, name, req):
        import http.client
        import json

        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request("POST", "/ops/" + name, body=json.dumps(req).encode("utf-8"),
                         headers={"Authorization": "Bearer " + self.token, "Content-Type": "application/json"})
            resp = conn.getresponse()
            return resp.status, json.loads(resp.read().decode("utf-8"))
        finally:
            conn.close()

    # 二つの op が HTTP から呼べ、正しい結果と不正入力の 400 が返ることを確かめる。
    def test_both_ops_callable_over_http(self):
        status, doc = self.post("utility_proofread_diff", {"original": "猫が好き", "revised": "犬が好き"})
        self.assertEqual(status, 200)
        self.assertEqual(doc["result"], {"items": [{"op": "replace", "old": "猫", "new": "犬", "start": 0}]})

        status, doc = self.post("utility_glossary_check",
                                {"pairs": [{"source": "猫", "target": "dog"}], "glossary": {"猫": "cat"}})
        self.assertEqual(status, 200)
        self.assertEqual(doc["result"], {"ok": False, "missing": [{"index": 0, "term": "猫"}]})

        status, doc = self.post("utility_proofread_diff", {"original": 1, "revised": "a"})
        self.assertEqual(status, 400)
        self.assertIn("error", doc)


if __name__ == "__main__":
    unittest.main()
