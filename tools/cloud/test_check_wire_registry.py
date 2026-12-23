# check_wire_registry.py の試験。一時フォルダに偽の core/cmd/mods/train を作り、検査の結果と終了コードを確かめる。
# {"責務":{"試験":"wire 検査の各問題（重複・未取り込み・LEARN_OPS 漏れ・非リテラル・OP_NAME 欠落）と、CLI の終了コードを確かめる"},
#  "処理":["一時フォルダに偽の train 層を作る","検査を関数または subprocess で実行する","出力の行と終了コードを期待値と比べる"],
#  "補足":"実リポジトリには触れない。作った一時フォルダは各試験の後に消す。"}

import contextlib
import io
import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_wire_registry as cwr  # noqa: E402

SCRIPT = HERE / "check_wire_registry.py"
TRAIN = pathlib.Path("core") / "cmd" / "mods" / "train"


class WireRegistryTest(unittest.TestCase):
    # {"責務":"各試験の前に、一時フォルダに偽の train 層を作る（正常な構成の既定値を入れる）","処理":["一時フォルダを作る","train フォルダを作る","正常な wire 二つ、assist_ops、serve_main を書く"],"副作用":{"ファイル":"一時フォルダに書く"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)
        self.train = self.root / TRAIN
        self.train.mkdir(parents=True)
        self.write_wire("wire_a_check.py", '"op_a"')
        self.write_wire("wire_b_check.py", '"op_b"')
        self.write("assist_ops.py", "import wire_a_check\nimport wire_b_check\n")
        self.write("serve_main.py", 'LEARN_OPS = ("op_a", "op_b")\n')

    # {"責務":"各試験の後に、一時フォルダを消す","処理":["一時フォルダを閉じて消す"],"副作用":{"ファイル":"一時フォルダを消す"}}
    def tearDown(self):
        self._tmp.cleanup()

    # {"責務":"train フォルダに任意の本文のファイルを書く","処理":["パスを組み立てる","UTF-8 で書く"],"引数":{"name":"ファイル名","text":"本文"},"副作用":{"ファイル":"train フォルダに書く"}}
    def write(self, name, text):
        (self.train / name).write_text(text, encoding="utf-8")

    # {"責務":"OP_NAME を持つ wire ファイルを書く","処理":["OP_NAME の代入の本文を組み立てる","wire ファイルとして書く"],"引数":{"name":"wire のファイル名","op_expr":"OP_NAME の右辺の式（そのまま書く）"},"副作用":{"ファイル":"train フォルダに書く"}}
    def write_wire(self, name, op_expr):
        self.write(name, f"OP_NAME = {op_expr}\n\ndef run(params=None):\n    return {{}}\n")

    # {"責務":"検査を実行し、標準出力の行の一覧と終了コードを返す","処理":["標準出力を捕まえる","cwr.main を --root 付きで呼ぶ","出力を行に分けて返す"],"戻り値":{"型":"tuple","内容":"(終了コード, 行の一覧)"},"副作用":{"ファイル":"読むだけ","通信":"なし"}}
    def run_main(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cwr.main(["--root", str(self.root)])
        return code, buf.getvalue().splitlines()

    # {"責務":"問題が無い構成では「問題なし」と終了コード 0 を返すことを確かめる","処理":["既定の正常な構成で検査する","終了コードが 0 で、出力が「問題なし」だけかを確かめる"],"戻り値":"試験の結果（assert）","副作用":{"ファイル":"なし","通信":"なし"}}
    def test_ok_prints_no_problem_and_exits_zero(self):
        code, lines = self.run_main()
        self.assertEqual(code, 0)
        self.assertEqual(lines, ["問題なし"])

    # {"責務":"同じ OP_NAME の wire が二つあると、重複として一行出し終了コード 1 を返すことを確かめる","処理":["wire_c に op_a と同じ OP_NAME を書く","assist_ops と serve_main を正しく揃える","検査して重複の行と終了コード 1 を確かめる"],"戻り値":"試験の結果（assert）","副作用":{"ファイル":"一時フォルダに wire_c を書く"}}
    def test_duplicate_op_name_is_reported(self):
        self.write_wire("wire_c_check.py", '"op_a"')
        self.write("assist_ops.py", "import wire_a_check\nimport wire_b_check\nimport wire_c_check\n")
        code, lines = self.run_main()
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 1)
        self.assertIn("重複 OP_NAME: op_a", lines[0])
        self.assertIn("wire_c_check.py", lines[0])

    # {"責務":"assist_ops から import されていない wire を未取り込みとして一行出すことを確かめる","処理":["assist_ops から wire_b の import を外す","検査して未取り込みの行と終了コード 1 を確かめる"],"戻り値":"試験の結果（assert）","副作用":{"ファイル":"一時フォルダの assist_ops を書き換える"}}
    def test_unimported_wire_is_reported(self):
        self.write("assist_ops.py", "import wire_a_check\n")
        code, lines = self.run_main()
        self.assertEqual(code, 1)
        self.assertEqual(lines, ["未取り込み: wire_b_check.py は assist_ops*.py から import されていません"])

    # {"責務":"OP_NAME が serve_main の LEARN_OPS に無い時、LEARN_OPS 漏れとして一行出すことを確かめる","処理":["serve_main から op_b を外す","検査して LEARN_OPS 漏れの行と終了コード 1 を確かめる"],"戻り値":"試験の結果（assert）","副作用":{"ファイル":"一時フォルダの serve_main を書き換える"}}
    def test_missing_in_learn_ops_is_reported(self):
        self.write("serve_main.py", 'LEARN_OPS = ("op_a",)\n')
        code, lines = self.run_main()
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 1)
        self.assertIn("LEARN_OPS 漏れ: op_b", lines[0])

    # {"責務":"OP_NAME が文字列リテラルでない時、その wire を問題として出すことを確かめる","処理":["wire_b の OP_NAME を連結の式にする","assist_ops と serve_main は揃えたまま検査する","非リテラルの行と終了コード 1 を確かめる"],"戻り値":"試験の結果（assert）","副作用":{"ファイル":"一時フォルダの wire_b を書き換える"}}
    def test_non_literal_op_name_is_reported(self):
        self.write_wire("wire_b_check.py", '"op_" + "b"')
        code, lines = self.run_main()
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 1)
        self.assertIn("wire_b_check.py: OP_NAME が文字列リテラルではありません", lines[0])

    # {"責務":"OP_NAME の代入が無い wire を問題として出すことを確かめる","処理":["wire_b から OP_NAME の行を外す","検査して OP_NAME 欠落の行と終了コード 1 を確かめる"],"戻り値":"試験の結果（assert）","副作用":{"ファイル":"一時フォルダの wire_b を書き換える"}}
    def test_missing_op_name_is_reported(self):
        self.write("wire_b_check.py", "def run(params=None):\n    return {}\n")
        code, lines = self.run_main()
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 1)
        self.assertIn("wire_b_check.py: OP_NAME がありません", lines[0])

    # {"責務":"コマンドラインで実行した時の終了コードと標準出力を確かめる（正常は 0、重複は 1）","処理":["正常な構成で subprocess から実行し、終了コード 0 と「問題なし」を確かめる","wire_c を重複させて実行し、終了コード 1 と重複の行を確かめる"],"戻り値":"試験の結果（assert）","副作用":{"ファイル":"一時フォルダの wire_c を書く","通信":"なし"}}
    def test_cli_exit_codes(self):
        ok = subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(self.root)],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertEqual(ok.stdout.strip(), "問題なし")

        self.write_wire("wire_c_check.py", '"op_a"')
        self.write("assist_ops.py", "import wire_a_check\nimport wire_b_check\nimport wire_c_check\n")
        bad = subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(self.root)],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
        self.assertIn("重複 OP_NAME", bad.stdout)

    # {"責務":"既定のルートが実リポジトリの train 層を指すことを確かめる","処理":["default_root を呼ぶ","serve_main.py が既定のルートの下に有るかを確かめる"],"戻り値":"試験の結果（assert）","副作用":{"ファイル":"なし","通信":"なし"}}
    def test_default_root_points_to_repository(self):
        root = cwr.default_root()
        self.assertTrue((root / TRAIN / "serve_main.py").is_file(), root)


if __name__ == "__main__":
    unittest.main()
