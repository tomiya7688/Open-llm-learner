# 道具 dataset_check の許可の範囲を確かめる。要求の datasets 以外のパス、形の誤り、正常な検査を含む。
# {"責務":{"test_agent_dataset_tool":"dataset_check 道具が、許されたファイルだけを検査することを確かめる"},
#  "処理":["許されたテキストファイルを作る","許可の外のパスと許可された パスで make_dataset_tool を呼ぶ","結果と拒否の理由を確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに入力ファイルを書く"}
import json
import os
import tempfile
import unittest

import agent


class TestAgentDatasetTool(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.inside = os.path.join(self.dir.name, "a.txt")
        self.outside = os.path.join(self.dir.name, "b.txt")
        with open(self.inside, "w", encoding="utf-8") as f:
            f.write("abc\n")
        with open(self.outside, "w", encoding="utf-8") as f:
            f.write("xyz\n")

    def tearDown(self):
        self.dir.cleanup()

    def test_allowed_path_is_checked(self):
        tool = agent.make_dataset_tool([self.inside])
        out = json.loads(tool({"path": self.inside, "kind": "text"}))
        self.assertEqual(out["result"]["lines"], 1)

    def test_path_outside_the_request_is_refused(self):
        tool = agent.make_dataset_tool([self.inside])
        with self.assertRaises(ValueError):
            tool({"path": self.outside, "kind": "text"})

    def test_bad_datasets_list_is_refused(self):
        for bad in ["a.txt", [""], [1], None]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    agent.make_dataset_tool(bad)

    def test_flow_action_uses_the_allowed_tool(self):
        # 要求の datasets に書いたファイルは ACTION から呼べ、外のファイルは ERROR の観察になる
        req = {"goal": "check", "model_dir": self.dir.name,
               "datasets": [self.inside], "max_steps": 2}
        allowed = agent.make_dataset_tool(req["datasets"])
        ok = agent.call_tool(json.dumps({"tool": "dataset_check", "args": {"path": self.inside}}),
                             tools={"dataset_check": allowed})
        self.assertTrue(ok["ok"])
        bad = agent.call_tool(json.dumps({"tool": "dataset_check", "args": {"path": self.outside}}),
                              tools={"dataset_check": allowed})
        self.assertFalse(bad["ok"])


if __name__ == "__main__":
    unittest.main()


class TestAgentEvalTool(unittest.TestCase):
    # eval_table 道具は、要求の datasets と model_dirs の中だけを評価する
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.data = os.path.join(self.dir.name, "d.txt")
        self.other = os.path.join(self.dir.name, "o.txt")
        for p in (self.data, self.other):
            with open(p, "w", encoding="utf-8") as f:
                f.write("abcabcabc\n")
        import ngram
        self.model = os.path.join(self.dir.name, "m")
        ngram.ngram_train({"dataset": self.data, "out_dir": self.model, "order": 3})

    def tearDown(self):
        self.dir.cleanup()

    def test_ngram_model_is_ranked_on_allowed_data(self):
        tool = agent.make_eval_tool([self.model], [self.data])
        out = json.loads(tool({"dataset": self.data}))
        self.assertEqual(out["best"], self.model)
        self.assertEqual(len(out["rows"]), 1)

    def test_dataset_outside_the_request_is_refused(self):
        tool = agent.make_eval_tool([self.model], [self.data])
        with self.assertRaises(ValueError):
            tool({"dataset": self.other})

    def test_bad_model_list_is_refused(self):
        with self.assertRaises(ValueError):
            agent.make_eval_tool([], [self.data])
