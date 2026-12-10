#!/usr/bin/env python3
# エージェントの周辺スクリプト（tools/cloud/agent_run.py）の試験。実行・記録・入力の誤りの終了コードを確かめる。
# {"責務":{"AgentScriptTest":"CLI が設定から実行し、記録を書き、誤りを終了コードで返すことを確かめる"},
#  "処理":["N-gram の成果物と設定を作る","CLI を実行して 0 を返し、記録が出ることを見る","設定が無い時は 2 を返す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SPEC = importlib.util.spec_from_file_location("agent_run", ROOT / "tools" / "cloud" / "agent_run.py")
agent_run = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(agent_run)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ngram  # noqa: E402


class AgentScriptTest(unittest.TestCase):
    # {"責務":{"AgentScriptTest":"CLI の実行・記録・終了コードを確かめる"},"処理":["一時フォルダを用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと N-gram の成果物を作る"},"処理":["N-gram を学習する"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        data = self.root / "d.txt"
        data.write_text("the cat sat on the mat. " * 30, encoding="utf-8")
        self.model = self.root / "ng"
        ngram.ngram_train({"dataset": str(data), "out_dir": str(self.model), "order": 3})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_runs_and_writes_log(self):
        # 設定から実行して 0 を返し、記録のファイルができる
        cfg = self.root / "cfg.json"
        cfg.write_text(json.dumps({"goal": "答えを出す", "model_dir": str(self.model), "max_steps": 1}),
                       encoding="utf-8")
        log = self.root / "out" / "run.jsonl"
        out = io.StringIO()
        with redirect_stdout(out):
            code = agent_run.main(["agent_run.py", str(cfg), "--log", str(log)])
        self.assertEqual(code, 0)
        self.assertIn("状態:", out.getvalue())
        self.assertTrue(log.exists())

    def test_missing_config_is_input_error(self):
        # 設定が無い時は入力の誤り（2）を返す
        err = io.StringIO()
        with redirect_stderr(err):
            code = agent_run.main(["agent_run.py", str(self.root / "none.json")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
