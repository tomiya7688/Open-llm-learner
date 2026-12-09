# 学習しない・n-gram の不正入力の拒否を、エラーの文言で確かめる（U183）。
# {"責務":{"module":"各 recipe の入力検査が、範囲外・形の誤り・欠けた成果物を ValueError で拒否することを確かめる"},
#  "処理":["一時フォルダに不正な dataset や成果物を作る","各 op を呼び、想定の文言の ValueError になることを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import json
import os
import tempfile
import unittest

import agent
import bm25
import ngram
import ranker
import rule_recipe


class RefusalTest(unittest.TestCase):
    # 各 op の拒否の文言を、一時フォルダの不正な入力で確かめる

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def path(self, name, text=None):
        p = os.path.join(self.d, name)
        if text is not None:
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
        return p

    def test_ngram_refusals(self):
        empty = self.path("empty.txt", "")
        with self.assertRaisesRegex(ValueError, "データが空です"):
            ngram.ngram_train({"dataset": empty, "out_dir": self.d, "order": 3, "k": 0.1})
        with self.assertRaisesRegex(ValueError, "データを読めません"):
            ngram.read_dataset(os.path.join(self.d, "missing.txt"))
        good = self.path("g.txt", "abcabc")
        with self.assertRaisesRegex(ValueError, "out_dir を指定してください"):
            ngram.ngram_train({"dataset": good, "order": 3, "k": 0.1})

    def test_bm25_refusals(self):
        with self.assertRaisesRegex(ValueError, "dataset のファイルが見つかりません"):
            bm25.bm25_build({"dataset": self.path("no.tsv"), "out_dir": self.d})
        with self.assertRaisesRegex(ValueError, "bm25.json が見つかりません"):
            bm25.bm25_search({"model_dir": self.d, "query": "x"})
        self.path("bm25.json", json.dumps({"format": "other", "version": "1"}))
        with self.assertRaisesRegex(ValueError, "bm25.json の形式または版が違います"):
            bm25._load(self.d)

    def test_ranker_refusals(self):
        with self.assertRaisesRegex(ValueError, "ranker.json が見つかりません"):
            ranker.ranker_rank({"model_dir": self.d, "query": "x", "candidates": ["a"]})
        self.path("ranker.json", json.dumps({"format": "other", "version": "1"}))
        with self.assertRaisesRegex(ValueError, "ranker.json の形式または版が違います"):
            ranker._load(self.d)

    def test_rule_refusals(self):
        with self.assertRaisesRegex(ValueError, "params は辞書にしてください"):
            rule_recipe.rule_build({"kind": "keyword", "params": [], "out_dir": self.d})
        self.path("rule.json", json.dumps({"format": "other", "version": "1"}))
        with self.assertRaisesRegex(ValueError, "rule.json の形式または版が違います"):
            rule_recipe._load(self.d)
        with self.assertRaisesRegex(ValueError, "values は欄の名前と文字列の値の辞書にしてください"):
            rule_recipe._render("{a}", ["x"])

    def test_agent_refusals(self):
        with self.assertRaisesRegex(ValueError, "runtime は空でない文字列にしてください"):
            agent.tool_judgment_check({"input": "a", "output": "b", "runtime": ""})
        with self.assertRaisesRegex(ValueError, "model_dirs は空でない文字列の配列にしてください"):
            agent.make_rule_tools([])
        with self.assertRaisesRegex(ValueError, "model_dirs は空でない文字列の配列にしてください"):
            agent.make_eval_tool([""], [])


if __name__ == "__main__":
    unittest.main()
