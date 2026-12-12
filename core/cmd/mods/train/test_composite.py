# 合成処理（composite.py）の試験。規則→検索→テンプレートの実行、不正な spec の拒否、規則一致時の停止を確かめる。
# {"責務":{"module":"run_composite と composite_run op の正常系・拒否・停止を確かめる"},
#  "処理":["小さな規則と BM25 索引を作る","段を順に実行して文字列を比べる","不正な入力の拒否と、停止後に後段を実行しないことを確かめる"]}
import os
import tempfile
import unittest

import bm25
import composite
import rule_recipe
import trainer

DOCS = ["the cat sat on the soft mat", "a dog barked at the mailman", "the engine of the red car started"]


# {"責務":{"_fixture":"キーワード規則と BM25 索引を一時フォルダに作る"},
#  "戻り値":"規則フォルダと索引フォルダ"}
def _fixture():
    d = tempfile.mkdtemp()
    rule_dir = os.path.join(d, "rule")
    rule_recipe.rule_build({"kind": "keyword", "params": {"terms": ["hello"]}, "out_dir": rule_dir})
    txt = os.path.join(d, "docs.txt")
    with open(txt, "w", encoding="utf-8") as f:
        f.write("\n".join(DOCS) + "\n")
    idx = os.path.join(d, "bm25")
    bm25.bm25_build({"dataset": txt, "out_dir": idx})
    return rule_dir, idx


class CompositeTest(unittest.TestCase):
    def test_rule_bm25_template(self):
        rule_dir, idx = _fixture()
        spec = {"stages": [
            {"kind": "rule", "model_dir": rule_dir, "reply": "こんにちは"},
            {"kind": "bm25", "index_dir": idx, "k": 2},
            {"kind": "template", "template": "Q={query} N={count} A={top}"},
        ]}
        out = composite.run_composite(spec, "car engine")
        self.assertEqual(out["text"], "Q=car engine N=1 A=the engine of the red car started")
        self.assertIsNone(out["stopped_at"])
        self.assertEqual(trainer.OPS["composite_run"]({"spec": spec, "query": "car engine"}), out)

    def test_rejections(self):
        ok = {"stages": [{"kind": "template", "template": "x"}]}
        with self.assertRaises(ValueError):
            composite.run_composite({"stages": []}, "q")
        with self.assertRaises(ValueError):
            composite.run_composite({"stages": [{"kind": "nope"}]}, "q")
        with self.assertRaises(ValueError):
            composite.run_composite(ok, "  ")
        with self.assertRaises(ValueError):
            composite.run_composite({"stages": [{"kind": "ranker", "model_dir": "x"}]}, "q")

    def test_rule_match_stops_later_stages(self):
        rule_dir, _ = _fixture()
        # 後段の索引は存在しない。実行されれば ValueError になる
        spec = {"stages": [
            {"kind": "rule", "model_dir": rule_dir, "reply": "こんにちは"},
            {"kind": "bm25", "index_dir": "/nonexistent"},
        ]}
        out = composite.run_composite(spec, "hello there")
        self.assertEqual(out, {"text": "こんにちは", "candidates": [], "stopped_at": 0})
        with self.assertRaises(ValueError):
            composite.run_composite(spec, "goodbye")


if __name__ == "__main__":
    unittest.main()
