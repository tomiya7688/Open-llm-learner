"""list_ops.py の単体試験（unittest、標準ライブラリのみ）。"""

import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import list_ops  # noqa: E402

SCRIPT = HERE / "list_ops.py"


class ListOpsTest(unittest.TestCase):
    # {
    #   "責務": "試験用の一時ディレクトリを作り、serve_main 風のファイルを書く補助を提供する",
    #   "処理": "setUp で TemporaryDirectory を作り、tearDown で削除する。write_src は内容を書いてパスを返す",
    #   "引数": {"text": "書き込む serve_main 風のソース（str）"},
    #   "戻り値": "書いたファイルの Path",
    #   "副作用": "一時ディレクトリにファイルを作る。tearDown で一時ディレクトリを消す",
    #   "エラー": "書き込みに失敗したら OSError をそのまま送出する",
    #   "補足": "テストごとに別の一時ディレクトリを使い、実際の serve_main.py には触れない"
    # }
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write_src(self, text: str) -> Path:
        path = self.tmp / "serve_main.py"
        path.write_text(text, encoding="utf-8")
        return path

    # {
    #   "責務": "基本的な LEARN_OPS の代入から名前を順に取り出せることを確かめる",
    #   "処理": "タプル一つの代入を含むソースを読み、期待する名前の順序と一致するかを比べる",
    #   "引数": {},
    #   "戻り値": "なし（失敗時は assert で報告する）",
    #   "副作用": "一時ディレクトリにソースを一つ書く",
    #   "エラー": "期待と違えば AssertionError",
    #   "補足": "コメント付きの行を含めて、末尾のコメントが影響しないことも確かめる"
    # }
    def test_ok_collects_names_in_order(self) -> None:
        src = self.write_src(
            'LEARN_OPS = ("alpha", "beta", "gamma")  # 末尾のコメント\n'
        )
        names = list_ops.collect_learn_ops(src.read_text(encoding="utf-8"))
        self.assertEqual(names, ["alpha", "beta", "gamma"])

    # {
    #   "責務": "同じ名前が複数回出ても初出の位置だけを残すことを確かめる",
    #   "処理": "同じ名前を含む二つの代入を読み、重複が除かれ初出の順序が保たれるかを比べる",
    #   "引数": {},
    #   "戻り値": "なし（失敗時は assert で報告する）",
    #   "副作用": "一時ディレクトリにソースを一つ書く",
    #   "エラー": "期待と違えば AssertionError",
    #   "補足": "後の代入で出た既出の名前は末尾に移動しないことを確かめる"
    # }
    def test_dedupe_keeps_first_occurrence(self) -> None:
        src = self.write_src(
            'LEARN_OPS = ("a", "b", "a")\n'
            'LEARN_OPS = LEARN_OPS + ("c", "b", "d")\n'
        )
        names = list_ops.collect_learn_ops(src.read_text(encoding="utf-8"))
        self.assertEqual(names, ["a", "b", "c", "d"])

    # {
    #   "責務": "素の代入と連結の代入が混ざっても、ファイル内の順序どおりに集めることを確かめる",
    #   "処理": "タプルの代入、連結の代入を二回、後ろに別の代入を書いたソースを読み、期待の順序と比べる",
    #   "引数": {},
    #   "戻り値": "なし（失敗時は assert で報告する）",
    #   "副作用": "一時ディレクトリにソースを一つ書く",
    #   "エラー": "期待と違えば AssertionError",
    #   "補足": "LEARN_OPS 以外の代入（OTHER）の文字列は含まれないことも確かめる"
    # }
    def test_multi_assignment_order(self) -> None:
        src = self.write_src(
            'OTHER = ("zzz",)\n'
            'LEARN_OPS = ("one", "two")\n'
            'LEARN_OPS = LEARN_OPS + ("three",)\n'
            'LEARN_OPS = LEARN_OPS + ("four", "five")\n'
        )
        names = list_ops.collect_learn_ops(src.read_text(encoding="utf-8"))
        self.assertEqual(names, ["one", "two", "three", "four", "five"])

    # {
    #   "責務": "LEARN_OPS が空のタプルの時に件数 0 の Markdown になることを確かめる",
    #   "処理": "空のタプルを代入したソースを読み、名前が空の list で、Markdown の件数が 0 で箇条書きが無いことを比べる",
    #   "引数": {},
    #   "戻り値": "なし（失敗時は assert で報告する）",
    #   "副作用": "一時ディレクトリにソースを一つ書く",
    #   "エラー": "期待と違えば AssertionError",
    #   "補足": "空でも代入があればエラーにしないことを確かめる"
    # }
    def test_empty_learn_ops(self) -> None:
        src = self.write_src("LEARN_OPS = ()\n")
        names = list_ops.collect_learn_ops(src.read_text(encoding="utf-8"))
        self.assertEqual(names, [])
        text = list_ops.render_markdown(names)
        self.assertIn("件数: 0", text.splitlines())
        self.assertFalse([ln for ln in text.splitlines() if ln.startswith("- ")])

    # {
    #   "責務": "LEARN_OPS の代入が無い時にエラーになることを確かめる",
    #   "処理": "LEARN_OPS の無いソースを読ませ、ValueError が出ることを確かめる",
    #   "引数": {},
    #   "戻り値": "なし（失敗時は assert で報告する）",
    #   "副作用": "一時ディレクトリにソースを一つ書く",
    #   "エラー": "ValueError が出なければ AssertionError",
    #   "補足": "空の一覧を黙って出すと取り違えに気づけないため、エラーにする方針を確かめる"
    # }
    def test_missing_assignment_raises(self) -> None:
        src = self.write_src("OTHER = ('x',)\n")
        with self.assertRaises(ValueError):
            list_ops.collect_learn_ops(src.read_text(encoding="utf-8"))

    # {
    #   "責務": "CLI の --out で Markdown ファイルが書かれ、中身が期待どおりかを確かめる",
    #   "処理": "一時ディレクトリの serve_main 風ファイルと出力先を指定して list_ops.py を子プロセスで実行し、終了コード 0、出力ファイルの存在、タイトル・件数・箇条書きを確かめる",
    #   "引数": {},
    #   "戻り値": "なし（失敗時は assert で報告する）",
    #   "副作用": "一時ディレクトリに入力と出力のファイルを作り、子プロセスを一つ起動する",
    #   "エラー": "終了コードや内容が違えば AssertionError",
    #   "補足": "出力先の親ディレクトリが無い場合も作られることを、ネストした出力先で確かめる"
    # }
    def test_cli_out_writes_file(self) -> None:
        src = self.write_src('LEARN_OPS = ("alpha", "beta", "alpha")\n')
        out = self.tmp / "nested" / "ops_list.md"
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--src", str(src), "--out", str(out)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(out.is_file())
        body = out.read_text(encoding="utf-8").splitlines()
        self.assertEqual(body[0], "# 学習操作の一覧（自動生成）")
        self.assertIn("件数: 2", body)
        self.assertIn("- `alpha`", body)
        self.assertIn("- `beta`", body)
        self.assertEqual(body.count("- `alpha`"), 1)

    # {
    #   "責務": "main() を標準出力モードで呼んだ時に、Markdown が標準出力へ出ることを確かめる",
    #   "処理": "--out を付けずに main を呼び、標準出力を捕まえて件数の行と終了コード 0 を比べる",
    #   "引数": {},
    #   "戻り値": "なし（失敗時は assert で報告する）",
    #   "副作用": "一時ディレクトリにソースを一つ書く。標準出力を一時的に差し替える",
    #   "エラー": "期待と違えば AssertionError",
    #   "補足": "存在しない入力を渡した時は終了コード 1 になり、標準エラーに出ることも確かめる"
    # }
    def test_main_stdout_and_missing_input(self) -> None:
        src = self.write_src('LEARN_OPS = ("only",)\n')
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = list_ops.main(["--src", str(src)])
        self.assertEqual(code, 0)
        self.assertIn("件数: 1", buf.getvalue().splitlines())

        err = io.StringIO()
        with redirect_stderr(err), redirect_stdout(io.StringIO()):
            code = list_ops.main(["--src", str(self.tmp / "missing.py")])
        self.assertEqual(code, 1)
        self.assertIn("エラー", err.getvalue())


if __name__ == "__main__":
    unittest.main()
