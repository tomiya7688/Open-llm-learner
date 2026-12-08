#!/usr/bin/env python3
# 「次」の合図のフック（prompt_cloud.py）の試験。「次」の時だけ単位を始め、他の文では何もしないことを確かめる。
# {"責務":{"PromptHookTest":"「次」の入力で単位が始まり、他の入力では始まらず、出力も出ないことを確かめる"},
#  "処理":["一時フォルダに本物のフックと偽の unit_start.sh を置く","入力を変えてフックを動かし、印のファイルと出力を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOOK = HERE.parent.parent / ".claude" / "hooks" / "prompt_cloud.py"


def make_project():
    # {"責務":{"make_project":"一時プロジェクトに、偽の unit_start.sh（呼ばれた印を残す）を置く"},
    #  "処理":["tools/cloud と .claude/hooks を作る","呼ばれたら印を残す unit_start.sh を置く"],
    #  "引数":[],"戻り値":"プロジェクトのパス（Path）"}
    root = Path(tempfile.mkdtemp(prefix="prompt-hook-test-"))
    (root / "tools" / "cloud").mkdir(parents=True)
    (root / ".claude" / "hooks").mkdir(parents=True)
    shutil.copy(HOOK, root / ".claude" / "hooks" / "prompt_cloud.py")
    start = root / "tools" / "cloud" / "unit_start.sh"
    start.write_text("#!/usr/bin/env bash\ntouch started.marker\n", encoding="utf-8")
    start.chmod(0o755)
    return root


def run_hook(root, prompt):
    # {"責務":{"run_hook":"フックに入力の JSON を渡して一度動かし、標準出力を返す"},
    #  "処理":["CLAUDE_PROJECT_DIR を一時プロジェクトにして実行する"],
    #  "引数":{"root":"プロジェクト","prompt":"利用者の入力"},"戻り値":"標準出力（str）"}
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(root))
    res = subprocess.run([sys.executable, str(root / ".claude" / "hooks" / "prompt_cloud.py")],
                         input=json.dumps({"prompt": prompt}), capture_output=True, text=True,
                         cwd=root, env=env)
    return res.stdout


class PromptHookTest(unittest.TestCase):
    # {"責務":{"PromptHookTest":"「次」と他の入力の場合分けを確かめる"},"処理":["場面ごとに一時プロジェクトを作り、後始末する"]}

    def setUp(self):
        # {"責務":{"setUp":"一時プロジェクトを用意する"},"処理":["作ったプロジェクトを後で消す登録をする"]}
        self.root = make_project()

    def tearDown(self):
        # {"責務":{"tearDown":"一時プロジェクトを消す"},"処理":["作ったフォルダを消す"]}
        shutil.rmtree(self.root, ignore_errors=True)

    def test_next_word_starts_unit_and_adds_context(self):
        # {"責務":{"test_next_word_starts_unit_and_adds_context":"「次」の時は単位を始め、読み替えの文脈を出すことを確かめる"}}
        out = run_hook(self.root, "次")
        self.assertTrue((self.root / "started.marker").exists())
        self.assertIn("additionalContext", out)
        self.assertIn("量のゲート", out)

    def test_other_text_does_not_start_unit(self):
        # {"責務":{"test_other_text_does_not_start_unit":"「次」以外の入力では単位を始めず、何も出さないことを確かめる"}}
        out = run_hook(self.root, "テストを直して")
        self.assertFalse((self.root / "started.marker").exists())
        self.assertEqual(out.strip(), "")


if __name__ == "__main__":
    unittest.main()
