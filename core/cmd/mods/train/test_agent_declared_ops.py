# 宣言の handler が既存の op（trainer.OPS の名前）を指せることを確かめる試験。
# {"責務":{"test_agent_declared_ops":"OPS の名前の宣言の検査・呼び出し・拒否と、TOOLS の挙動が変わらないことを確かめる"},
#  "処理":["一時フォルダに宣言ファイルを書く","OPS に試験用の op を一時的に加える","検査・合流・呼び出しを確かめ、OPS を元に戻す"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに宣言ファイルを書く。trainer.OPS は試験中だけ一時的に変える"}
import json
import os
import tempfile
import unittest

import agent
import trainer

PROBE_OP = "_declared_probe_op"


def decl(**kw):
    base = {"name": "probe_tool", "description": "試験用", "handler": PROBE_OP,
            "inputs": [{"name": "n", "type": "integer", "default": 7}, {"name": "s", "type": "string"}]}
    base.update(kw)
    return base


class TestAgentDeclaredOps(unittest.TestCase):
    def setUp(self):
        # 試験用の op を OPS に一時的に加える（tearDown で必ず外す）
        self.calls = []

        def probe_op(req):
            # 受け取った辞書をそのまま記録し、結果を返す
            self.calls.append(req)
            return {"echo": req["s"], "n": req["n"]}

        self._had = PROBE_OP in trainer.OPS
        trainer.OPS[PROBE_OP] = probe_op

    def tearDown(self):
        if not self._had:
            trainer.OPS.pop(PROBE_OP, None)

    def test_ops_name_declaration_accepted(self):
        # OPS の実在の名前（tokenize）を指す宣言が検査を通る
        merged = agent.merge_declared_tools(agent.TOOLS, [decl(name="tok_probe", handler="tokenize")])
        self.assertIn("tok_probe", merged)
        self.assertIsNot(merged["tok_probe"], trainer.OPS["tokenize"])  # 関数そのものではなく包んだ道具

    def test_missing_name_rejected(self):
        # TOOLS にも OPS にも無い名前は拒否する
        for handler in ["no_such_op", "", "TOOLS_missing"]:
            with self.assertRaises(ValueError):
                agent.merge_declared_tools(agent.TOOLS, [decl(handler=handler)])
        with self.assertRaises(ValueError):
            agent.merge_declared_tools(agent.TOOLS, [decl(handler=None)])

    def test_ops_tool_passes_inputs_and_returns_result(self):
        # 宣言の既定値を補った辞書を OPS の関数へそのまま渡し、その結果を返す
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump({"tools": [decl()]}, f)
            decls = agent.load_tool_declarations(p)
        merged = agent.merge_declared_tools(agent.TOOLS, decls)
        out = merged["probe_tool"]({"s": "hi"})
        self.assertEqual(out, {"echo": "hi", "n": 7})
        self.assertEqual(self.calls, [{"s": "hi", "n": 7}])
        with self.assertRaises(ValueError):
            merged["probe_tool"]({})  # 必須の s が無い
        with self.assertRaises(ValueError):
            merged["probe_tool"]({"s": "x", "n": "7"})  # 型の誤りは OPS へ渡さない
        self.assertEqual(len(self.calls), 1)

    def test_ops_declaration_does_not_touch_tools(self):
        # OPS を指す宣言を合流させても TOOLS の内容は変わらない
        before = dict(agent.TOOLS)
        agent.merge_declared_tools(agent.TOOLS, [decl()])
        self.assertEqual(agent.TOOLS, before)
        self.assertEqual(set(agent.TOOLS), {"txt2img_request", "judgment_check"})

    def test_tools_name_still_wins_and_existing_handler_works(self):
        # TOOLS と同名の op があっても、宣言は TOOLS の道具を指す（既存の挙動）
        base = {"h": lambda a: "tools"}
        trainer.OPS["h"] = lambda a: "ops"
        try:
            merged = agent.merge_declared_tools(base, [decl(handler="h", inputs=[])])
            self.assertEqual(merged["probe_tool"]({}), "tools")
        finally:
            trainer.OPS.pop("h", None)

    def test_non_string_handler_rejected(self):
        with self.assertRaises(ValueError):
            agent.merge_declared_tools(agent.TOOLS, [decl(handler=["train"])])


if __name__ == "__main__":
    unittest.main()
