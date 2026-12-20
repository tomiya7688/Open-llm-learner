# neo_call_list（許可リスト一覧 CLI）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"neo_call_list の一覧出力、件数の一致、1 行 1 件、引数の拒否を試験する"}}
import contextlib
import io
import unittest

from neo_call_list import main, neo_call_list
from neo_call_op import _ALLOWED_NAMES


class NeoCallListTest(unittest.TestCase):
    # {"責務":{"NeoCallListTest":"許可リストの一覧出力と引数の扱いを試験する"}}

    # 試験名: 出力の名前の件数は neo_call_op の許可リストと一致する
    def test_listed_count_matches_allowlist(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            count = neo_call_list()
        self.assertEqual(count, len(_ALLOWED_NAMES))
        lines = buf.getvalue().splitlines()
        # 最後の行は件数なので、名前の行は件数より 1 つ少ない
        self.assertEqual(len(lines) - 1, len(_ALLOWED_NAMES))

    # 試験名: 出力は 1 行に 1 件で、名前の行に重複が無く許可リストと同じ集合になる
    def test_output_is_one_name_per_line(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            neo_call_list()
        lines = buf.getvalue().splitlines()
        names = lines[:-1]
        for name in names:
            with self.subTest(name=name):
                # 1 行の中に空白や別の名前を含まない
                self.assertEqual(name, name.strip())
                self.assertNotIn(" ", name)
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(set(names), set(_ALLOWED_NAMES))

    # 試験名: 最後の行は件数を示し、出力は同じ内容を毎回返す
    def test_last_line_is_count_and_output_is_stable(self):
        first = io.StringIO()
        with contextlib.redirect_stdout(first):
            neo_call_list()
        lines = first.getvalue().splitlines()
        self.assertEqual(lines[-1], "合計 " + str(len(_ALLOWED_NAMES)) + " 件")
        second = io.StringIO()
        with contextlib.redirect_stdout(second):
            neo_call_list()
        self.assertEqual(first.getvalue(), second.getvalue())

    # 試験名: 引数なしの main は終了コード 0 で一覧を出す
    def test_main_without_args_lists_all(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main([])
        self.assertEqual(code, 0)
        self.assertEqual(len(buf.getvalue().splitlines()) - 1, len(_ALLOWED_NAMES))

    # 試験名: 余計な引数があると一覧を出さず終了コード 2 を返す
    def test_main_with_extra_args_is_rejected(self):
        buf = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
            code = main(["neo_elapsed_text"])
        self.assertEqual(code, 2)
        self.assertEqual(buf.getvalue(), "")
        self.assertIn("使い方", err.getvalue())


if __name__ == "__main__":
    unittest.main()
