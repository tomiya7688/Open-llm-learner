# 回答の複数案（alternatives.py・U2010）の試験。既定が 1、範囲外と型の誤りの拒否、案の数と乱数の種、案の一覧を確かめる。
# {"責務":{"module":"案の数の検査、案ごとの要求、案の一覧の作成、op の kind の検査"},
#  "処理":["偽の run で案の数と一覧を確かめる","範囲外・型の誤りを拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import alternatives  # noqa: E402
import ngram  # noqa: E402
import package  # noqa: E402
import serve_package  # noqa: E402


def fake_run(body):
    # {"責務":{"fake_run":"試験用の偽の生成。種と温度で決まる文を返す（package_run の形と同じ kind・text を持つ）"},"引数":{"body":"要求の辞書"},"戻り値":"kind と text を持つ辞書"}
    return {"kind": "text", "text": "seed=%d temp=%s" % (body.get("seed", 0), body.get("temperature", 0))}


class AlternativesTest(unittest.TestCase):
    # {"責務":{"AlternativesTest":"回答の複数案の検査と作成を確かめる"},"処理":["各試験で偽の run を渡す"],"引数":{},"戻り値":{},"副作用":{}}

    # {"責務":{"test_default_is_one":"alternatives が無い時、案の数は 1（従来どおり）"}}
    def test_default_is_one(self):
        self.assertEqual(alternatives.count_of({}), 1)
        self.assertEqual(alternatives.count_of({"text": "x"}), 1)

    # {"責務":{"test_range_is_one_to_three":"1・3 は受理し、0・4 は拒否する"}}
    def test_range_is_one_to_three(self):
        self.assertEqual(alternatives.count_of({"alternatives": 1}), 1)
        self.assertEqual(alternatives.count_of({"alternatives": 3}), 3)
        for bad in (0, 4, -1, 100):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    alternatives.count_of({"alternatives": bad})

    # {"責務":{"test_types_are_refused":"真偽値・文字列・小数・null は整数でないので拒否する"}}
    def test_types_are_refused(self):
        for bad in (True, False, "2", 2.0, None, [2]):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    alternatives.count_of({"alternatives": bad})

    # {"責務":{"test_plan_bodies_shift_seed_and_drop_key":"案ごとに種を一つずつずらし、alternatives を要求から外す"}}
    def test_plan_bodies_shift_seed_and_drop_key(self):
        bodies = alternatives.plan_bodies({"text": "a", "seed": 5, "alternatives": 3}, 3)
        self.assertEqual([b["seed"] for b in bodies], [5, 6, 7])
        for b in bodies:
            self.assertNotIn("alternatives", b)
            self.assertEqual(b["text"], "a")

    # {"責務":{"test_plan_bodies_raises_temperature_for_several":"案が二つ以上で温度が 0 なら温度を上げ、一件の時は変えない"}}
    def test_plan_bodies_raises_temperature_for_several(self):
        many = alternatives.plan_bodies({"text": "a"}, 2)
        self.assertEqual(many[0]["temperature"], alternatives.SAMPLE_TEMPERATURE)
        one = alternatives.plan_bodies({"text": "a"}, 1)
        self.assertNotIn("temperature", one[0])
        kept = alternatives.plan_bodies({"text": "a", "temperature": 0.3}, 2)
        self.assertEqual(kept[1]["temperature"], 0.3)

    # {"責務":{"test_plan_bodies_refuses_bad_seed":"seed が整数でなければ ValueError"}}
    def test_plan_bodies_refuses_bad_seed(self):
        with self.assertRaises(ValueError):
            alternatives.plan_bodies({"seed": "1"}, 2)

    # {"責務":{"test_one_alternative_is_the_plain_result":"案が一つの時、run の結果をそのまま返し、alternatives を足さない（既定の従来の形）"}}
    def test_one_alternative_is_the_plain_result(self):
        res = alternatives.make_alternatives(fake_run, {"text": "a"})
        self.assertEqual(res, {"kind": "text", "text": "seed=0 temp=0"})
        self.assertNotIn("alternatives", res)

    # {"責務":{"test_several_alternatives_are_listed":"案が二つ以上の時、先頭の結果に案の一覧（alternatives）を足す。件数は案の数と同じ"}}
    def test_several_alternatives_are_listed(self):
        res = alternatives.make_alternatives(fake_run, {"text": "a", "alternatives": 3})
        self.assertEqual(res["text"], "seed=0 temp=%s" % alternatives.SAMPLE_TEMPERATURE)
        self.assertEqual(len(res["alternatives"]), 3)
        self.assertEqual(res["alternatives"][2], "seed=2 temp=%s" % alternatives.SAMPLE_TEMPERATURE)

    # {"責務":{"test_make_refuses_out_of_range_before_running":"範囲外の案の数は run を一度も呼ばずに ValueError になる"}}
    def test_make_refuses_out_of_range_before_running(self):
        calls = []

        def counting(body):
            calls.append(body)
            return {"kind": "text", "text": ""}

        with self.assertRaises(ValueError):
            alternatives.make_alternatives(counting, {"alternatives": 9})
        self.assertEqual(calls, [])

    # {"責務":{"test_op_refuses_other_kinds":"alternatives_op は kind が text 以外なら ValueError（画像は扱わない）"}}
    def test_op_refuses_other_kinds(self):
        with self.assertRaises(ValueError):
            alternatives.alternatives_op({"kind": "image_generate", "package_dir": "x", "text": "a"})


class ServePackageAlternativesTest(unittest.TestCase):
    # {"責務":{"ServePackageAlternativesTest":"/package が alternatives を案の数として扱うことを、実サーバーで確かめる（U2010）"},"処理":["文の生成だけのパッケージを一つ立てる","案の数の正常・誤りの応答を送る"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}

    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"会話モデルだけの成果物を作り、ループバックのサーバーを起こす"},"処理":["一時フォルダにコーパスと会話モデルを作る","パッケージを作って start_package で起こす"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダ"}}
        cls.tmp = tempfile.TemporaryDirectory()
        root = cls.tmp.name
        corpus = os.path.join(root, "corpus.txt")
        with open(corpus, "w", encoding="utf-8") as f:
            f.write("the team scored a goal\nthe player won the match\n")
        conv = os.path.join(root, "conv")
        ngram.ngram_train({"dataset": corpus, "out_dir": conv, "order": 3, "k": 0.1})
        pkg = os.path.join(root, "pkg")
        package.package_build({"out_dir": pkg, "roles": {"conversation": conv}})
        cls.server = serve_package.start_package(pkg, port=0)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        # {"責務":{"tearDownClass":"サーバーを止め、一時フォルダを消す"},"処理":["shutdown と server_close を呼ぶ","一時フォルダを消す"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを消す"}}
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def _post(self, body):
        # {"責務":{"_post":"/package へ JSON を送り、状態と応答の辞書を返す"},"引数":{"body":"要求の辞書"},"戻り値":"(状態, 辞書)","副作用":{"通信":"ループバックへ送る"}}
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/package", data=json.dumps(body).encode("utf-8"),
                                     method="POST", headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read())

    def test_one_alternative_keeps_the_plain_reply(self):
        # 案が一つなら従来の返答の形（alternatives を含まない）
        status, doc = self._post({"kind": "text", "text": "the team", "max_new_tokens": 8, "alternatives": 1})
        self.assertEqual(status, 200)
        self.assertEqual(doc["kind"], "text")
        self.assertNotIn("alternatives", doc)

    def test_several_alternatives_are_listed(self):
        # 案が三つなら、案の一覧が三件届く
        status, doc = self._post({"kind": "text", "text": "the team", "max_new_tokens": 8, "alternatives": 3})
        self.assertEqual(status, 200)
        self.assertEqual(len(doc["alternatives"]), 3)
        self.assertTrue(all(isinstance(t, str) for t in doc["alternatives"]))

    def test_wrong_alternatives_are_refused_with_400(self):
        # 範囲外・型の誤り・段階応答との併用・文の生成以外は 400 で拒否する
        for body in ({"text": "a", "alternatives": 4},
                     {"text": "a", "alternatives": "2"},
                     {"text": "a", "alternatives": 2, "stream": True},
                     {"kind": "image_describe", "alternatives": 2}):
            with self.subTest(body=body):
                status, doc = self._post(dict(body, kind=body.get("kind", "text")))
                self.assertEqual(status, 400)
                self.assertIn("error", doc)


if __name__ == "__main__":
    unittest.main()
