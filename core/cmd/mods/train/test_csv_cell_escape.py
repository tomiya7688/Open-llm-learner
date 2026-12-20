"""escape_csv_cell の試験。正常系・境界・型違いを確かめる。"""

import csv
import io
import unittest

from csv_cell_escape import escape_csv_cell


class EscapeCsvCellTest(unittest.TestCase):
    # 特殊文字のない値は変更せず、そのまま返すことを確かめる
    def test_plain_value_is_unchanged(self):
        self.assertEqual(escape_csv_cell("hello"), "hello")

    # 空文字は引用符を付けず、そのまま空文字を返すことを確かめる
    def test_empty_string_is_unchanged(self):
        self.assertEqual(escape_csv_cell(""), "")

    # カンマを含む値は全体を二重引用符で囲むことを確かめる
    def test_comma_is_quoted(self):
        self.assertEqual(escape_csv_cell("a,b"), '"a,b"')

    # 二重引用符は二つに重ね、全体を囲むことを確かめる
    def test_double_quote_is_doubled_and_quoted(self):
        self.assertEqual(escape_csv_cell('say "hi"'), '"say ""hi"""')

    # LF の改行を含む値は引用符で囲むことを確かめる
    def test_newline_is_quoted(self):
        self.assertEqual(escape_csv_cell("line1\nline2"), '"line1\nline2"')

    # CR の改行を含む値も引用符で囲むことを確かめる
    def test_carriage_return_is_quoted(self):
        self.assertEqual(escape_csv_cell("a\rb"), '"a\rb"')

    # 空白だけの値は特殊文字ではないので、そのまま返すことを確かめる
    def test_spaces_only_are_unchanged(self):
        self.assertEqual(escape_csv_cell("   "), "   ")

    # 引用符だけの値は、二つに重ねてから囲むことを確かめる
    def test_only_double_quote(self):
        self.assertEqual(escape_csv_cell('"'), '""""')

    # 複数の特殊文字が混ざった値も、標準の csv モジュールで元に戻ることを確かめる
    def test_round_trip_with_csv_reader(self):
        original = 'x, "y"\nz'
        escaped = escape_csv_cell(original)
        row = next(csv.reader(io.StringIO(escaped + ",tail\n")))
        self.assertEqual(row, [original, "tail"])

    # int を渡したとき TypeError になることを確かめる
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            escape_csv_cell(1)

    # None を渡したとき TypeError になることを確かめる
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            escape_csv_cell(None)

    # bytes を渡したとき TypeError になることを確かめる
    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            escape_csv_cell(b"a,b")


if __name__ == "__main__":
    unittest.main()
