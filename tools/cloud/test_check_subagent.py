#!/usr/bin/env python3
# 実装の委任の検査（check_subagent.py）の試験（U363）。
# {"責務":{"CheckSubagentTest":"Implemented-By の記録の有無と model の許可を、一時 git リポジトリで確かめる"},
#  "処理":["一時フォルダに git リポジトリを作り、origin/main を基点に実装・非実装のコミットを積む","作業フォルダをそこへ移して検査の main を呼ぶ","標準出力と終了コードを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_subagent as c  # noqa: E402

IDENT = {
    "GIT_AUTHOR_NAME": "test",
    "GIT_AUTHOR_EMAIL": "test@example.invalid",
    "GIT_COMMITTER_NAME": "test",
    "GIT_COMMITTER_EMAIL": "test@example.invalid",
}


class CheckSubagentTest(unittest.TestCase):
    # {"責務":{"CheckSubagentTest":"実装コミットの記録と model の許可を、一時 git リポジトリで確かめる"}}

    def setUp(self):
        # {"責務":{"setUp":"一時 git リポジトリを作り、origin/main を基点にして作業フォルダをそこへ移す"},"処理":["リポジトリを作って基点のコミットを置く","refs/remotes/origin/main を基点に向ける","作業フォルダを移す登録をする"]}
        self.repo = Path(tempfile.mkdtemp(prefix="check-subagent-test-"))
        self.old_cwd = os.getcwd()
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        self.addCleanup(os.chdir, self.old_cwd)
        self.git("init", "-q")
        self.commit("README.txt", "base\n", "基点")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        os.chdir(self.repo)

    def git(self, *args):
        # {"責務":{"git":"一時リポジトリで git を実行し、標準出力を返す"},"引数":{"args":"git に渡す引数"},"戻り値":"標準出力の文字列"}
        env = {**os.environ, **IDENT}
        return subprocess.run(["git", "-C", str(self.repo), *args], capture_output=True, text=True, check=True, env=env).stdout

    def commit(self, path, body, message):
        # {"責務":{"commit":"ファイルを書いて一つのコミットを作る"},"引数":{"path":"書くファイル","body":"中身","message":"コミット本文"}}
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
        self.git("add", path)
        self.git("commit", "-q", "-m", message)

    def run_main(self):
        # {"責務":{"run_main":"検査の main を呼び、終了コードと標準出力を返す"},"戻り値":{"code":"終了コード","out":"標準出力の文字列"}}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                c.main()
                code = 0
            except SystemExit as e:
                code = e.code
        return code, buf.getvalue()

    def test_allowed_model_passes(self):
        # {"責務":{"test_allowed_model_passes":"許可内の model=haiku の記録がある実装コミットが OK になることを確かめる"}}
        self.commit("core/a.go", "package a\n", "実装\n\nImplemented-By: subagent model=haiku\n")
        code, out = self.run_main()
        self.assertEqual(code, 0, out)
        self.assertIn("OK ", out)
        self.assertIn("model=haiku", out)

    def test_missing_record_fails(self):
        # {"責務":{"test_missing_record_fails":"Implemented-By の記録が無い実装コミットが失敗することを確かめる"}}
        self.commit("tools/b.py", "x = 1\n", "実装（記録なし）")
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("Implemented-By の記録が無い", out)

    def test_disallowed_model_fails(self):
        # {"責務":{"test_disallowed_model_fails":"許可外の model=gpt の記録が失敗することを確かめる"}}
        self.commit("docs/c.md", "# c\n", "設計\n\nImplemented-By: subagent model=gpt\n")
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("model が許可外: gpt", out)

    def test_non_code_commit_is_skipped(self):
        # {"責務":{"test_non_code_commit_is_skipped":"対象の外のファイルだけのコミットは記録が無くても検査しないことを確かめる"}}
        self.commit("notes.txt", "memo\n", "メモ")
        code, out = self.run_main()
        self.assertEqual(code, 0, out)
        self.assertEqual(out, "")

    # {"責務":{"test_rules_only_commit_is_not_checked":"ルール文書だけのコミットは記録が無くても対象外で、NG にも表示にもならないことを確かめる"}}
    def test_rules_only_commit_is_not_checked(self):
        self.commit(".claude/cloud-rules/COMMENT_RULES.md", "# rules\n", "ルール文書")
        code, out = self.run_main()
        self.assertEqual(code, 0, out)
        self.assertEqual(out, "")

    # {"責務":{"test_backlog_only_with_record_passes":"作業表だけの変更で Backlog-Update に作業IDがあれば OK になることを確かめる"}}
    def test_backlog_only_with_record_passes(self):
        self.commit(".claude/cloud-rules/UNIT_BACKLOG.tsv", "U363\tdone\n", "作業表\n\nBacklog-Update: U363 U364\n")
        code, out = self.run_main()
        self.assertEqual(code, 0, out)
        self.assertIn("OK ", out)
        self.assertIn("backlog=U363 U364", out)

    # {"責務":{"test_backlog_only_without_record_fails":"作業表だけの変更で Backlog-Update が無ければ NG になることを確かめる"}}
    def test_backlog_only_without_record_fails(self):
        self.commit(".claude/cloud-rules/UNIT_BACKLOG_DONE.tsv", "U363\tdone\n", "作業表（記録なし）")
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("Backlog-Update の記録が無い", out)

    # {"責務":{"test_backlog_comma_separated_ids_fail":"Backlog-Update の作業IDがカンマ区切りなら NG になることを確かめる"},"処理":["作業表だけのコミットを作る","Backlog-Update に U363,U364 を書く","NG と作業IDの不正の表示を確かめる"]}
    def test_backlog_comma_separated_ids_fail(self):
        self.commit(".claude/cloud-rules/UNIT_BACKLOG.tsv", "U363\tdone\n", "作業表\n\nBacklog-Update: U363,U364\n")
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("NG ", out)
        self.assertIn("Backlog-Update の作業IDが不正: U363,U364", out)

    # {"責務":{"test_code_without_implemented_by_fails":"core/ の変更で Implemented-By が無ければ NG になることを確かめる"}}
    def test_code_without_implemented_by_fails(self):
        self.commit("core/d.go", "package d\n", "実装（記録なし）")
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("Implemented-By の記録が無い", out)

    # {"責務":{"test_mixed_code_and_backlog_needs_both":"コードと作業表を同時に変えたコミットは、Implemented-By だけでは NG になることを確かめる"}}
    # {"責務":{"test_mixed_code_and_backlog_needs_both":"設計書と作業表を同時に変えたコミットは、Implemented-By だけでは NG になることを確かめる"},"処理":["設計書と作業表を同じコミットに入れる","Implemented-By だけを本文に書く","Backlog-Update の記録が無いと表示されることを確かめる"]}
    def test_mixed_code_and_backlog_needs_both(self):
        # 設計書と作業表を同じコミットに入れる
        (self.repo / "docs").mkdir(exist_ok=True)
        (self.repo / "docs/e.md").write_text("# e\n", encoding="utf-8")
        (self.repo / ".claude/cloud-rules").mkdir(parents=True, exist_ok=True)
        (self.repo / ".claude/cloud-rules/UNIT_BACKLOG.tsv").write_text("U365\tdone\n", encoding="utf-8")
        self.git("add", "docs/e.md", ".claude/cloud-rules/UNIT_BACKLOG.tsv")
        self.git("commit", "-q", "-m", "設計と作業表\n\nImplemented-By: subagent model=sonnet\n")
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("Backlog-Update の記録が無い", out)


if __name__ == "__main__":
    unittest.main()
