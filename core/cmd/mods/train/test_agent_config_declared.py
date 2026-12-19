#!/usr/bin/env python3
# エージェントの設定の tools_declaration（道具の宣言ファイルの指定・U466）の試験。宣言の道具が使えること、未知の handler と同名を拒否することを確かめる。
# {"責務":{"module":"agent_config の tools_declaration の検査と解決、agent_run の宣言の合流、拒否の規則を確かめる"},
#  "処理":["宣言の道具を一時的に OPS へ加えて呼べることを見る","未知の handler・同名・壊れた宣言を拒否する","設定ファイルの相対パスを設定の場所から解決する"],
#  "引数":[],"戻り値":[],"副作用":"一時フォルダに書く。trainer.OPS は試験中だけ一時的に変える"}
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent  # noqa: E402
import agent_config  # noqa: E402
import ngram  # noqa: E402
import trainer  # noqa: E402

PROBE_OP = "_declared_config_probe_op"


class AgentConfigDeclaredTest(unittest.TestCase):
    # {"責務":{"AgentConfigDeclaredTest":"tools_declaration の設定と宣言の道具の使用を確かめる"},"処理":["一時フォルダと N-gram の成果物と試験用の op を用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダ・N-gram の成果物・試験用の op を用意する"},"処理":["N-gram を学習する","試験用の op を OPS へ一時的に加える"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.model = self.root / "ng"
        ngram.ngram_train({"dataset": self._write("d.txt", "the cat sat on the mat. " * 30),
                           "out_dir": str(self.model), "order": 3})
        self.calls = []

        def probe_op(req):
            # 受け取った辞書を記録し、結果を返す
            self.calls.append(req)
            return {"echo": req.get("s"), "n": req.get("n")}

        self._had = PROBE_OP in trainer.OPS
        trainer.OPS[PROBE_OP] = probe_op

    def tearDown(self):
        # {"責務":{"tearDown":"試験用の op を外し、一時フォルダを消す"},"処理":["OPS から試験用の op を外す","一時フォルダを消す"],"引数":[],"戻り値":[]}
        if not self._had:
            trainer.OPS.pop(PROBE_OP, None)
        self._tmp.cleanup()

    def _write(self, name, text):
        # {"責務":{"_write":"一時フォルダにテキストを書いてパスを返す"},"引数":{"name":"ファイル名","text":"内容"},"戻り値":{"path":"パス（文字列）"}}
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return str(p)

    def _decl(self, decls, name="tools.json"):
        # {"責務":{"_decl":"宣言ファイルを書いてパスを返す（形は {\"tools\": [...]}）"},"引数":{"decls":"宣言の一覧","name":"ファイル名"},"戻り値":{"path":"パス（文字列）"}}
        return self._write(name, json.dumps({"tools": decls}, ensure_ascii=False))

    def _probe(self, name="probe_tool", handler=PROBE_OP):
        # {"責務":{"_probe":"試験用の宣言 1 件を作る（既定値 n = 7 の入力を持つ）"},"引数":{"name":"道具名","handler":"処理名"},"戻り値":{"decl":"宣言の辞書"}}
        return {"name": name, "description": "試験用", "handler": handler,
                "inputs": [{"name": "n", "type": "integer", "default": 7}, {"name": "s", "type": "string"}]}

    def _config(self, **extra):
        # {"責務":{"_config":"設定ファイルを書いてパスを返す"},"引数":{"extra":"鍵と値"},"戻り値":{"path":"パス（文字列）"}}
        cfg = {"goal": "答えを出す", "model_dir": str(self.model), "max_steps": 1}
        cfg.update(extra)
        return self._write("cfg.json", json.dumps(cfg, ensure_ascii=False))

    def test_key_resolved_relative_to_config(self):
        # 相対パスは設定ファイルの場所を基にし、絶対パスはそのまま使う
        self._decl([self._probe()], name="decls/tools.json")
        req = agent_config.load_config(self._config(tools_declaration="decls/tools.json"))
        self.assertEqual(req["tools_declaration"], str(self.root / "decls" / "tools.json"))
        abs_path = str(self.root / "decls" / "tools.json")
        req2 = agent_config.load_config(self._config(tools_declaration=abs_path))
        self.assertEqual(req2["tools_declaration"], abs_path)

    def test_wrong_value_is_refused(self):
        # 空・文字列以外の値は拒否する
        for bad in ("", 3, [], None):
            with self.assertRaises(ValueError, msg=str(bad)):
                agent_config.load_config(self._config(tools_declaration=bad))

    def test_declared_tool_is_usable_in_run(self):
        # 宣言の道具は、tools の名前に書けば許可され、既定値を補った辞書で既存の処理を呼ぶ
        path = self._decl([self._probe()])
        captured = {}

        def fake_flow(goal, generate, max_steps=4, tools=None, max_seconds=None, interrupted=None):
            captured["tools"] = tools
            return {"status": "final", "answer": "ok", "steps": []}

        with mock.patch.object(agent, "run_flow", side_effect=fake_flow):
            res = agent.agent_run({"goal": "x", "model_dir": str(self.model), "max_steps": 1,
                                   "tools": ["probe_tool"], "tools_declaration": path})
        self.assertEqual(res["status"], "final")
        self.assertEqual(set(captured["tools"]), {"probe_tool"})
        out = captured["tools"]["probe_tool"]({"s": "hi"})
        self.assertEqual(out, {"echo": "hi", "n": 7})
        self.assertEqual(self.calls, [{"s": "hi", "n": 7}])
        self.assertEqual(set(agent.TOOLS), {"txt2img_request", "judgment_check"})  # 組み込みは変わらない

    def test_undeclared_name_is_refused(self):
        # 宣言に無い道具の名前は、この要求では使えない（拒否）
        path = self._decl([self._probe()])
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x", "model_dir": str(self.model), "tools": ["no_such_tool"],
                             "tools_declaration": path})

    def test_unknown_handler_is_refused_at_run(self):
        # TOOLS にも OPS にも無い handler の宣言は、実行の前に拒否する
        path = self._decl([self._probe(handler="no_such_op")])
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x", "model_dir": str(self.model), "max_steps": 1,
                             "tools": ["probe_tool"], "tools_declaration": path})
        # 設定ファイルから読んだ場合も、空の handler は実行の前に拒否する
        self._decl([self._probe(handler="")], name="blank.json")
        with self.assertRaises(ValueError):
            agent_config.run_config(self._config(tools_declaration="blank.json", tools=["probe_tool"]))

    def test_name_collision_is_refused(self):
        # 組み込みの道具と同じ名前は拒否する（全体を拒否し、どの道具も使わせない）
        path = self._decl([self._probe(name="txt2img_request")])
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x", "model_dir": str(self.model), "tools": ["txt2img_request"],
                             "tools_declaration": path})

    def test_broken_declaration_is_refused(self):
        # 読めない・JSON でない・形が違う宣言は拒否する
        bad_json = self._write("bad.json", "{ not json")
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x", "model_dir": str(self.model), "tools_declaration": bad_json})
        no_such = str(self.root / "missing.json")
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x", "model_dir": str(self.model), "tools_declaration": no_such})
        not_list = self._write("shape.json", json.dumps({"tools": {"name": "x"}}))
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x", "model_dir": str(self.model), "tools_declaration": not_list})
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x", "model_dir": str(self.model), "tools_declaration": ""})

    def test_run_config_with_declaration_writes_log(self):
        # 設定ファイルから宣言を読んで実行し、記録の最後は要約になる
        self._decl([self._probe()])
        log = self.root / "logs" / "run.jsonl"
        agent_config.run_config(self._config(tools_declaration="tools.json", tools=["probe_tool"]), str(log))
        rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(rows[-1]["kind"], "summary")


if __name__ == "__main__":
    unittest.main()
