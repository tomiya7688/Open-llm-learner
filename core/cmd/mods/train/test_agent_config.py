#!/usr/bin/env python3
# エージェントの設定ファイルと行動の記録（U264）の試験。未知の鍵・道具の絞り込み・記録の形式を確かめる。
# {"責務":{"AgentConfigTest":"設定の検査、道具の絞り込み、行動の記録の形式を確かめる"},
#  "処理":["未知の鍵と型の誤りを拒否する","道具を絞り、知らない名前を拒否する","記録が JSONL で、最後に要約があることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent  # noqa: E402
import agent_config  # noqa: E402
import ngram  # noqa: E402


class AgentConfigTest(unittest.TestCase):
    # {"責務":{"AgentConfigTest":"設定・道具の絞り込み・記録を確かめる"},"処理":["一時フォルダを用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと N-gram の成果物を作る"},"処理":["N-gram を学習する"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.model = self.root / "ng"
        ngram.ngram_train({"dataset": self._write("d.txt", "the cat sat on the mat. " * 30),
                           "out_dir": str(self.model), "order": 3})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def _write(self, name, text):
        # {"責務":{"_write":"一時フォルダにテキストを書いてパスを返す"},"引数":{"name":"ファイル名","text":"内容"},"戻り値":{"path":"パス（文字列）"}}
        p = self.root / name
        p.write_text(text, encoding="utf-8")
        return str(p)

    def _config(self, **extra):
        # {"責務":{"_config":"設定ファイルを書いてパスを返す"},"引数":{"extra":"鍵と値"},"戻り値":{"path":"パス（文字列）"}}
        cfg = {"goal": "答えを出す", "model_dir": str(self.model), "max_steps": 2}
        cfg.update(extra)
        return self._write("cfg.json", json.dumps(cfg, ensure_ascii=False))

    def test_unknown_key_and_wrong_types_are_refused(self):
        # 未知の鍵・空の目標・道具の数の超過は拒否する
        with self.assertRaises(ValueError):
            agent_config.load_config(self._config(bogus=1))
        with self.assertRaises(ValueError):
            agent_config.load_config(self._config(goal=""))
        with self.assertRaises(ValueError):
            agent_config.load_config(self._config(tools=[]))

    def test_tools_are_restricted_to_listed_names(self):
        # 絞った道具だけが使え、知らない名前は拒否する
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x", "model_dir": str(self.model), "tools": ["no_such_tool"]})
        res = agent.agent_run({"goal": "x", "model_dir": str(self.model), "max_steps": 1,
                               "tools": ["txt2img_request"]})
        self.assertIn(res["status"], ("final", "max_steps"))

    def test_log_is_jsonl_with_summary(self):
        # 記録は 1 行 1 件の JSON で、最後の行が要約になる
        log = self.root / "logs" / "run.jsonl"
        agent_config.run_config(self._config(), str(log))
        lines = log.read_text(encoding="utf-8").splitlines()
        rows = [json.loads(line) for line in lines]
        self.assertEqual(rows[-1]["kind"], "summary")
        self.assertTrue(all(r["kind"] in ("step", "summary") for r in rows))

    def test_budget_stops_the_flow(self):
        # 時間の予算を超えたら、理由（budget）つきで止まる。範囲外の予算は拒否する
        import time as _t

        def slow(prompt):
            _t.sleep(0.05)
            return "ACTION: txt2img_request {}"
        res = agent.run_flow("x", slow, max_steps=8, tools={}, max_seconds=0.01)
        self.assertEqual(res["status"], "budget")
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x", "model_dir": str(self.model), "max_seconds": 0})


if __name__ == "__main__":
    unittest.main()
