#!/usr/bin/env python3
# 変更量の測定（unit_size.sh）の数え方を、一時的な git リポジトリで確かめる試験。
# {"責務":{"UnitSizeTest":"変更量が、追加と削除の合計・生成物の除外・バイナリの扱い・目安の判定どおりに数えられることを確かめる"},
#  "処理":["一時リポジトリに基点のコミットを作り、変更を足してコミットする","unit_size.sh を基点つきで動かし、合計と終了コードを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def git(root, *args):
    # {"責務":{"git":"一時リポジトリで git を一つ動かし、標準出力を返す"},
    #  "処理":["作者を固定して実行し、失敗したら例外にする"],"引数":{"root":"リポジトリ","args":"git の引数"},"戻り値":"標準出力（str）"}
    res = subprocess.run(["git", "-C", str(root), "-c", "user.email=t@example.invalid", "-c", "user.name=t", *args],
                         capture_output=True, text=True, check=True)
    return res.stdout.strip()


def commit_all(root, message):
    # {"責務":{"commit_all":"変更を全て足してコミットし、そのコミットの SHA を返す"},
    #  "処理":["git add -A と commit をする","HEAD の SHA を返す"],"引数":{"root":"リポジトリ","message":"コミットの説明"},"戻り値":"SHA（str）"}
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", message)
    return git(root, "rev-parse", "HEAD")


def measure(root, base, target=None):
    # {"責務":{"measure":"unit_size.sh を基点つきで動かし、終了コードと標準出力を返す"},
    #  "処理":["引数に基点と目安を渡して実行する"],"引数":{"root":"リポジトリ","base":"基点のSHA","target":"目安の行数（省略可）"},
    #  "戻り値":"(終了コード, 標準出力)"}
    args = ["bash", str(root / "tools" / "cloud" / "unit_size.sh"), base]
    if target is not None:
        args.append(str(target))
    res = subprocess.run(args, capture_output=True, text=True, cwd=root)
    return res.returncode, res.stdout


class UnitSizeTest(unittest.TestCase):
    # {"責務":{"UnitSizeTest":"変更量の数え方の四つの場面（追加と削除・生成物の除外・バイナリ・目安の判定）を確かめる"},
    #  "処理":["場面ごとに一時リポジトリを作り、後始末する"]}

    def setUp(self):
        # {"責務":{"setUp":"基点のコミットを作った一時リポジトリを用意する"},
        #  "処理":["git init し、基点となる Go ファイルをコミットする","基点の SHA を保存する"]}
        self.root = Path(tempfile.mkdtemp(prefix="unit-size-test-"))
        git(self.root, "init", "-q")
        (self.root / "tools" / "cloud").mkdir(parents=True)
        shutil.copy(HERE / "unit_size.sh", self.root / "tools" / "cloud" / "unit_size.sh")
        (self.root / "main.go").write_text("package main\n\nfunc a() {}\n", encoding="utf-8")
        self.base = commit_all(self.root, "基点")

    def tearDown(self):
        # {"責務":{"tearDown":"一時リポジトリを消す"},"処理":["作ったフォルダを消す"]}
        shutil.rmtree(self.root, ignore_errors=True)

    def test_counts_added_and_deleted_lines(self):
        # {"責務":{"test_counts_added_and_deleted_lines":"追加と削除の合計が、そのまま変更量になることを確かめる"}}
        (self.root / "main.go").write_text("package main\n" + "x := 1\n" * 30, encoding="utf-8")
        commit_all(self.root, "変更")
        code, out = measure(self.root, self.base)
        # 基点の 3 行のうち 2 行（空行と関数）を削除し、30 行を追加する
        self.assertIn("ファイル数: 1", out)
        self.assertIn("追加: 30 / 削除: 2 / 合計: 32 行", out)
        self.assertEqual(code, 2, out)

    def test_excluded_files_are_not_counted(self):
        # {"責務":{"test_excluded_files_are_not_counted":"ロックファイル・生成物・PDF は変更量に入らないことを確かめる"}}
        (self.root / "go.lock").write_text("y\n" * 500, encoding="utf-8")
        (self.root / "gen.pb.go").write_text("z\n" * 500, encoding="utf-8")
        (self.root / "doc.pdf").write_text("p\n" * 500, encoding="utf-8")
        commit_all(self.root, "除外の対象")
        code, out = measure(self.root, self.base)
        self.assertIn("合計: 0 行", out, out)

    def test_binary_file_counts_as_zero(self):
        # {"責務":{"test_binary_file_counts_as_zero":"バイナリの変更は行として数えない（0 として扱う）ことを確かめる"}}
        (self.root / "data.bin").write_bytes(bytes(range(256)) * 4)
        commit_all(self.root, "バイナリ")
        code, out = measure(self.root, self.base)
        self.assertIn("合計: 0 行", out, out)

    def test_reaching_target_is_exit_0(self):
        # {"責務":{"test_reaching_target_is_exit_0":"目安に届けば exit 0 で届いたと出すことを確かめる"}}
        (self.root / "main.go").write_text("package main\n" + "x := 1\n" * 30, encoding="utf-8")
        commit_all(self.root, "変更")
        code, out = measure(self.root, self.base, target=20)
        self.assertEqual(code, 0, out)
        self.assertIn("目安に届きました", out)


if __name__ == "__main__":
    unittest.main()
