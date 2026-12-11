#!/usr/bin/env python3
# 設定の register_declarations（宣言の道具の永続登録・U516）の試験。
# {"責務":{"module":"load_config から register_tool_declarations が呼ばれ、TOOLS へ残ること、既定では残らないこと、誤りの拒否を確かめる"},
#  "引数":[],"戻り値":[],"副作用":"一時フォルダに書く。agent.TOOLS と trainer.OPS は試験後に元へ戻す"}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent  # noqa: E402
import agent_config  # noqa: E402
import trainer  # noqa: E402

OP = "_reg_decl_probe_op"
NAME = "reg_decl_probe_tool"


class RegisterDeclarationsTest(unittest.TestCase):
    # {"責務":{"RegisterDeclarationsTest":"永続登録の配線を確かめる"},"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダ・試験用 op・宣言ファイルを用意し、TOOLS の状態を控える"},"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self._tools = dict(agent.TOOLS)
        self._reg = dict(agent_config._REGISTERED)
        trainer.OPS[OP] = lambda req: {"ok": True}
        decl = {"name": NAME, "description": "試験", "handler": OP, "inputs": [{"name": "n", "type": "integer", "default": 1}]}
        (self.root / "t.json").write_text(json.dumps({"tools": [decl]}), encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"TOOLS・OPS・登録記録を元へ戻す"},"引数":[],"戻り値":[]}
        agent.TOOLS.clear()
        agent.TOOLS.update(self._tools)
        agent_config._REGISTERED.clear()
        agent_config._REGISTERED.update(self._reg)
        trainer.OPS.pop(OP, None)
        self._tmp.cleanup()

    def _cfg(self, **extra):
        # {"責務":{"_cfg":"設定ファイルを書いてパスを返す"},"引数":{"extra":"鍵と値"},"戻り値":{"path":"パス"}}
        cfg = {"goal": "g", "model_dir": "m", "tools_declaration": "t.json"}
        cfg.update(extra)
        p = self.root / "cfg.json"
        p.write_text(json.dumps(cfg), encoding="utf-8")
        return str(p)

    def test_default_does_not_register(self):
        req = agent_config.load_config(self._cfg())
        self.assertNotIn(NAME, agent.TOOLS)
        self.assertIn("tools_declaration", req)

    def test_register_adds_to_tools(self):
        req = agent_config.load_config(self._cfg(register_declarations=True))
        self.assertIn(NAME, agent.TOOLS)
        self.assertNotIn("tools_declaration", req)
        self.assertNotIn("register_declarations", req)

    def test_register_twice_is_ok(self):
        agent_config.load_config(self._cfg(register_declarations=True))
        agent_config.load_config(self._cfg(register_declarations=True))
        self.assertIn(NAME, agent.TOOLS)

    def test_false_flag_keeps_old_path(self):
        req = agent_config.load_config(self._cfg(register_declarations=False))
        self.assertNotIn(NAME, agent.TOOLS)
        self.assertIn("tools_declaration", req)

    def test_bad_flag_and_missing_declaration(self):
        with self.assertRaises(ValueError):
            agent_config.load_config(self._cfg(register_declarations="yes"))
        p = self.root / "c2.json"
        p.write_text(json.dumps({"goal": "g", "model_dir": "m", "register_declarations": True}), encoding="utf-8")
        with self.assertRaises(ValueError):
            agent_config.load_config(str(p))

    def test_bad_declaration_leaves_tools_unchanged(self):
        (self.root / "t.json").write_text(json.dumps({"tools": [{"name": "x"}]}), encoding="utf-8")
        before = dict(agent.TOOLS)
        with self.assertRaises(ValueError):
            agent_config.load_config(self._cfg(register_declarations=True))
        self.assertEqual(agent.TOOLS, before)


if __name__ == "__main__":
    unittest.main()
