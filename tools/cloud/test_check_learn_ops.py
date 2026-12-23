# check_learn_ops.py の試験。一時ファイルを使い、正常・非文字列・名前の形式・重複・構文エラー・終了コード・読めないファイルを確かめる。
# {"責務":{"test_check_learn_ops":"check_learn_ops の書式検査の振る舞いを unittest で確かめる"},"処理":["一時ディレクトリに検査用のファイルを書く","check_source・check_file・main（CLI）の結果を比べる"],"補足":"標準ライブラリだけを使う。実際の serve_main.py は見ず、テスト用のソースだけを使う。"}
import contextlib
import io
import pathlib
import subprocess
import sys
import tempfile
import unittest

import check_learn_ops

SCRIPT = pathlib.Path(__file__).with_name("check_learn_ops.py")


# {"責務":{"write_file":"一時ディレクトリに検査用のファイルを書き、そのパスを返す"},"処理":["ディレクトリの下に名前のファイルを作る","UTF-8 で本文を書く"],"引数":{"directory":"一時ディレクトリのパス","name":"作るファイルの名前","text":"ファイルの本文"},"戻り値":{"パス":"作ったファイルのパス"},"副作用":{"ファイル":"一時ディレクトリに一つのファイルを作る"}}
def write_file(directory, name, text):
    path = pathlib.Path(directory) / name
    path.write_text(text, encoding="utf-8")
    return path


# {"責務":{"LearnOpsCheckTest":"check_learn_ops の書式検査の試験を一まとめにする"},"フィールド":{},"補足":"各試験は一時ディレクトリを使い、終わると後始末する。"}
class LearnOpsCheckTest(unittest.TestCase):

    # {"責務":{"test_ok_returns_no_problems":"正しい書式の LEARN_OPS は問題なしになることを確かめる"},"処理":["最初の tuple と LEARN_OPS + の代入を含むソースを作る","check_source を呼ぶ"],"引数":{"self":"テストのインスタンス"},"戻り値":[]}
    def test_ok_returns_no_problems(self):
        source = (
            'LEARN_OPS = ("train", "evaluate")\n'
            'LEARN_OPS = LEARN_OPS + ("utility_eta_op",)\n'
        )
        self.assertEqual(check_learn_ops.check_source(source), [])

    # {"責務":{"test_non_string_element_is_reported":"文字列でない要素（数値・変数名）が行番号つきで報告されることを確かめる"},"処理":["数値の要素を含むソースを検査する","変数名の要素を含むソースを検査する"],"引数":{"self":"テストのインスタンス"},"戻り値":[]}
    def test_non_string_element_is_reported(self):
        problems = check_learn_ops.check_source('LEARN_OPS = ("train", 1)\n')
        self.assertEqual(len(problems), 1)
        self.assertIn("1: 要素が文字列の定数ではありません", problems[0])
        problems = check_learn_ops.check_source('x = 1\nLEARN_OPS = LEARN_OPS + ("a", x)\n')
        self.assertEqual(len(problems), 1)
        self.assertIn("2: 要素が文字列の定数ではありません", problems[0])

    # {"責務":{"test_bad_name_is_reported":"名前の形式に合わない要素（大文字・記号）が報告されることを確かめる"},"処理":["大文字を含む名前と記号を含む名前を検査する"],"引数":{"self":"テストのインスタンス"},"戻り値":[]}
    def test_bad_name_is_reported(self):
        problems = check_learn_ops.check_source('LEARN_OPS = ("Bad_Name", "ok-name")\n')
        self.assertEqual(len(problems), 2)
        self.assertIn("'Bad_Name'", problems[0])
        self.assertIn("'ok-name'", problems[1])

    # {"責務":{"test_duplicate_is_reported_with_name":"ファイル全体で重複した名前が、名前と先の行つきで報告されることを確かめる"},"処理":["最初の tuple と後の代入に同じ名前を置く","重複の問題が一件だけ、名前つきで出ることを見る"],"引数":{"self":"テストのインスタンス"},"戻り値":[]}
    def test_duplicate_is_reported_with_name(self):
        source = (
            'LEARN_OPS = ("train", "evaluate")\n'
            'LEARN_OPS = LEARN_OPS + ("train",)\n'
        )
        problems = check_learn_ops.check_source(source)
        self.assertEqual(len(problems), 1)
        self.assertIn("2: 重複: train（先の行 1）", problems[0])

    # {"責務":{"test_parse_error_is_reported":"引用符が欠けた構文エラーが、行つきの一件として報告されることを確かめる"},"処理":["閉じ引用符の無いソースを検査する"],"引数":{"self":"テストのインスタンス"},"戻り値":[]}
    def test_parse_error_is_reported(self):
        problems = check_learn_ops.check_source('LEARN_OPS = ("train, "evaluate")\n')
        self.assertEqual(len(problems), 1)
        self.assertIn("構文エラー", problems[0])

    # {"責務":{"test_cli_exit_code":"CLI が正常な時に 0、問題がある時に 1 を返すことを確かめる"},"処理":["正常な一時ファイルを引数にして実行し、終了コード 0 と「問題なし」を見る","問題のある一時ファイルを引数にして実行し、終了コード 1 と問題の行を見る"],"引数":{"self":"テストのインスタンス"},"戻り値":[]}
    def test_cli_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = write_file(tmp, "good.py", 'LEARN_OPS = ("train",)\n')
            bad = write_file(tmp, "bad.py", 'LEARN_OPS = ("train", "Train")\n')
            ok = subprocess.run([sys.executable, str(SCRIPT), str(good)], capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertEqual(ok.stdout.strip(), "問題なし")
            ng = subprocess.run([sys.executable, str(SCRIPT), str(bad)], capture_output=True, text=True)
            self.assertEqual(ng.returncode, 1, ng.stdout + ng.stderr)
            self.assertIn("'Train'", ng.stdout)

    # {"責務":{"test_unreadable_file_is_reported":"存在しないファイルを指定した時、読めない旨が一件出て終了コード 1 になることを確かめる"},"処理":["存在しないパスで check_file を呼ぶ","存在しないパスで main を呼ぶ"],"引数":{"self":"テストのインスタンス"},"戻り値":[]}
    def test_unreadable_file_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = pathlib.Path(tmp) / "none.py"
            problems = check_learn_ops.check_file(missing)
            self.assertEqual(len(problems), 1)
            self.assertIn("読めません", problems[0])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(check_learn_ops.main(["prog", str(missing)]), 1)


if __name__ == "__main__":
    unittest.main()
