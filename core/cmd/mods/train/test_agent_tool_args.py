# 道具を呼ぶ直前の引数検査（call_tool の schemas）を確かめる。必須欠落は拒否され、正しい呼出しは通ることを含む。
# {"責務":{"test_agent_tool_args":"定義のある道具は、必須欠落の呼出しを拒否し、正しい呼出しを通す"},
#  "処理":["必須 path を持つ定義を用意する","必須の欠落した呼出しを拒否されることを確かめる","正しい呼出しが道具に届き観察になることを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"なし"}
import json
import unittest

import agent


class TestAgentToolArgs(unittest.TestCase):
    # 必須欠落は道具を呼ばずに ERROR で拒否し、正しい呼出しは道具の結果を観察として返す
    def test_missing_required_arg_is_rejected_and_valid_call_passes(self):
        calls = []
        tools = {"echo": lambda a: calls.append(a) or "done"}
        schemas = {"echo": {"required": {"path": "str"}, "optional": {}}}

        bad = agent.call_tool(json.dumps({"tool": "echo", "args": {}}), tools, schemas)
        self.assertFalse(bad["ok"])
        self.assertTrue(bad["observation"].startswith("ERROR:"))
        self.assertEqual(calls, [])  # 拒否された時は道具が呼ばれない

        good = agent.call_tool(json.dumps({"tool": "echo", "args": {"path": "a.txt"}}), tools, schemas)
        self.assertTrue(good["ok"])
        self.assertEqual(good["observation"], "done")
        self.assertEqual(calls, [{"path": "a.txt"}])


if __name__ == "__main__":
    unittest.main()
