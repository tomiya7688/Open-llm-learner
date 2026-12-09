# エージェントの学習しない検索の道具（rule_run・bm25_search）の試験。要求の model_dirs の外を拒否することを確かめる。
# {"責務":{"module":"make_rule_tools の道具が、許された成果物だけを読み、外は拒否することを確かめる"},
#  "処理":["keyword と BM25 の成果物を作る","許された成果物では結果を返すか確かめる","許されていないフォルダは拒否されるか確かめる"]}
import json
import os
import tempfile
import unittest

import agent
import bm25
import rule_recipe


class AgentRuleToolsTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp()
        self.rule_dir = os.path.join(d, "rule")
        rule_recipe.rule_build({"kind": "keyword", "params": {"terms": ["猫"]}, "out_dir": self.rule_dir})
        data = os.path.join(d, "docs.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("cat sat\nzebra here\n")
        self.bm25_dir = os.path.join(d, "bm25")
        bm25.bm25_build({"dataset": data, "out_dir": self.bm25_dir})
        self.tools = agent.make_rule_tools([self.rule_dir, self.bm25_dir])

    def test_rule_tool_runs_on_listed_artifact(self):
        out = json.loads(self.tools["rule_run"]({"model_dir": self.rule_dir, "input": "猫"}))
        self.assertTrue(out["matched"])

    def test_bm25_tool_runs_on_listed_artifact(self):
        out = json.loads(self.tools["bm25_search"]({"model_dir": self.bm25_dir, "query": "zebra"}))
        self.assertEqual(out["results"][0]["doc"], 1)

    def test_folder_outside_the_request_is_refused(self):
        outside = tempfile.mkdtemp()
        with self.assertRaises(ValueError):
            self.tools["rule_run"]({"model_dir": outside, "input": "猫"})
        with self.assertRaises(ValueError):
            self.tools["bm25_search"]({"model_dir": outside, "query": "zebra"})

    def test_bad_list_is_refused(self):
        for bad in ["x", [], [""], None]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                agent.make_rule_tools(bad)


if __name__ == "__main__":
    unittest.main()
