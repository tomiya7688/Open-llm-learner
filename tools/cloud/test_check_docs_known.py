#!/usr/bin/env python3
# 設計書検査（check_docs.py）の既知の警告の試験。既知の警告は --strict でも失敗せず、新しい警告だけが失敗することを確かめる。
# {"責務":{"module":"既知の警告（KNOWN_WARNINGS）を除外し、新しい警告だけを --strict で失敗させる判定を確かめる"},
#  "処理":["既知の一覧の中身を確かめる","一時フォルダに既知の警告と新しい警告を再現して検査を動かす","終了コードと表示を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))

import check_docs  # noqa: E402

SCRIPT = TOOLS / "check_docs.py"
AGENT = "design/agent-runner.md: 冒頭40行に要約の項目がありません: 状態・最終確認日"
NEW = "design/new-doc.md: 冒頭40行に要約の項目がありません: 目的・状態・最終確認日"


class CheckDocsKnownTest(unittest.TestCase):
    # {"責務":{"CheckDocsKnownTest":"既知の警告の一覧と、--strict の判定を確かめる"},
    #  "処理":["一時フォルダに docs を作り、検査スクリプトを動かす"]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを用意する"},"処理":["作ったフォルダを後で消す登録をする"]}
        self.dir = Path(tempfile.mkdtemp(prefix="check-docs-known-test-"))

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["作ったフォルダを消す"]}
        shutil.rmtree(self.dir, ignore_errors=True)

    def write_docs(self, extra=None):
        # {"責務":{"write_docs":"目次と、要約が欠けた既知の文書（と任意の追加文書）を一時 docs に書く"},
        #  "処理":["README.md に両方へのリンクを書く","design/agent-runner.md は目的だけを持つ（既知の警告になる）","extra があれば追加する"],
        #  "引数":{"extra":"追加する文書の相対パスと本文の辞書（無ければ None）"}}
        docs = self.dir / "docs"
        (docs / "design").mkdir(parents=True)
        links = "- [A](design/agent-runner.md)\n"
        (docs / "design" / "agent-runner.md").write_text("# A\n\n目的: 試験\n", encoding="utf-8")
        for rel, body in (extra or {}).items():
            (docs / rel).write_text(body, encoding="utf-8")
            links += f"- [{rel}]({rel})\n"
        (docs / "README.md").write_text("# 目次\n\n" + links, encoding="utf-8")
        return docs

    def run_check(self, docs, *args):
        # {"責務":{"run_check":"検査スクリプトを動かし、終了コードと標準出力を返す"},
        #  "引数":{"docs":"docs のパス","args":"追加の引数"},"戻り値":"(終了コード, 標準出力)"}
        res = subprocess.run([sys.executable, str(SCRIPT), str(docs), *args],
                             capture_output=True, text=True, encoding="utf-8")
        return res.returncode, res.stdout

    def test_known_list_has_the_two_fixed_warnings(self):
        # {"責務":{"test_known_list_has_the_two_fixed_warnings":"既知の一覧が固定の二件だけであることを確かめる"}}
        self.assertEqual(check_docs.KNOWN_WARNINGS,
                         frozenset({AGENT,
                                    "design/openai-compatible-runtime.md: 冒頭40行に要約の項目がありません: 状態・最終確認日"}))

    def test_unknown_warnings_filters_only_known_ones(self):
        # {"責務":{"test_unknown_warnings_filters_only_known_ones":"既知の文言を除き、新しい文言だけが残ることを確かめる"}}
        self.assertEqual(check_docs.unknown_warnings([AGENT, NEW]), [NEW])
        self.assertEqual(check_docs.unknown_warnings([AGENT]), [])

    def test_known_warning_passes_under_strict(self):
        # {"責務":{"test_known_warning_passes_under_strict":"既知の警告だけの docs は --strict でも問題なしで終わることを確かめる"},
        #  "処理":["既知の警告だけの docs を --strict で動かす","終了コード 0 と「問題なし」を確かめる"]}
        docs = self.write_docs()
        code, out = self.run_check(docs, "--strict")
        self.assertIn(AGENT, out)  # 警告の表示は従来どおり出る
        self.assertEqual(code, 0, out)
        self.assertIn("結果: 問題なし", out)

    def test_new_warning_fails_only_under_strict(self):
        # {"責務":{"test_new_warning_fails_only_under_strict":"新しい警告は --strict の時だけ失敗し、既定の実行では失敗しないことを確かめる"},
        #  "処理":["新しい警告を含む docs を既定と --strict で動かす","終了コードを確かめる"]}
        docs = self.write_docs({"design/new-doc.md": "# B\n\n本文だけ\n"})
        code, out = self.run_check(docs)
        self.assertEqual(code, 0, out)
        self.assertIn(NEW, out)
        code, out = self.run_check(docs, "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("結果: 指摘あり", out)


if __name__ == "__main__":
    unittest.main()
