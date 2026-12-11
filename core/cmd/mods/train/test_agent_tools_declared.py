# 宣言による道具の登録（U345）を確かめる試験。
# {"責務":{"test_agent_tools_declared":"宣言の読み込み・検査・合流と、既存の道具が変わらないことを確かめる"},
#  "処理":["一時フォルダに宣言を書く","読み込み・合流を呼ぶ","結果と拒否を確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに宣言ファイルを書く"}
import json
import os
import tempfile
import unittest

import agent


def decl(**kw):
    base = {"name": "echo_text", "description": "試験用", "handler": "judgment_check",
            "inputs": [{"name": "runtime", "type": "string", "default": "x"}]}
    base.update(kw)
    return base


class TestAgentToolsDeclared(unittest.TestCase):
    def test_load_and_merge(self):
        calls = []
        base = {"h": lambda a: calls.append(a) or "ok"}
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump({"tools": [decl(handler="h", inputs=[
                    {"name": "n", "type": "integer", "default": 3}, {"name": "s", "type": "string"}])]}, f)
            decls = agent.load_tool_declarations(p)
        merged = agent.merge_declared_tools(base, decls)
        self.assertEqual(merged["echo_text"]({"s": "a"}), "ok")
        self.assertEqual(calls[0], {"s": "a", "n": 3})
        with self.assertRaises(ValueError):
            merged["echo_text"]({})  # 必須が無い
        with self.assertRaises(ValueError):
            merged["echo_text"]({"s": 1})  # 型の誤り
        self.assertNotIn("echo_text", base)

    def test_bad_names(self):
        for n in ["Echo", "a-b", "", "日本", None]:
            with self.assertRaises(ValueError):
                agent.merge_declared_tools(agent.TOOLS, [decl(name=n)])

    def test_bad_type(self):
        with self.assertRaises(ValueError):
            agent.merge_declared_tools(agent.TOOLS, [decl(inputs=[{"name": "a", "type": "list"}])])

    def test_unknown_handler(self):
        with self.assertRaises(ValueError):
            agent.merge_declared_tools(agent.TOOLS, [decl(handler="nope")])

    def test_duplicate_names(self):
        with self.assertRaises(ValueError):
            agent.merge_declared_tools(agent.TOOLS, [decl(name="judgment_check")])
        with self.assertRaises(ValueError):
            agent.merge_declared_tools(agent.TOOLS, [decl(), decl()])

    def test_existing_tools_unchanged(self):
        before = dict(agent.TOOLS)
        merged = agent.merge_declared_tools(agent.TOOLS, [decl()])
        self.assertEqual(agent.TOOLS, before)
        self.assertEqual(set(before), {"txt2img_request", "judgment_check"})
        self.assertIs(merged["judgment_check"], agent.tool_judgment_check)
        self.assertIs(merged["txt2img_request"], agent.tool_build_request)

    def test_default_type_checked_and_bool_not_integer(self):
        with self.assertRaises(ValueError):
            agent.merge_declared_tools(agent.TOOLS, [decl(inputs=[{"name": "a", "type": "integer", "default": True}])])

    def test_bad_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.json")
            with open(p, "w") as f:
                f.write("[]")
            with self.assertRaises(ValueError):
                agent.load_tool_declarations(p)
            with self.assertRaises(ValueError):
                agent.load_tool_declarations(os.path.join(d, "none.json"))


if __name__ == "__main__":
    unittest.main()
