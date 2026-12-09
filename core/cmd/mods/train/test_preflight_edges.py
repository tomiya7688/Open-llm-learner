# Preflight の境界値と誤り入力の試験。空の正解・空の文・上限ちょうど・多バイト文字・不正な文字コードを確かめる。
# {"責務":{"test_preflight_edges":"Preflight が境界の値を正しく判定し、誤りを行番号つきで報告することを確かめる"},
#  "処理":["空白だけの正解・文を、阻害する誤りとして数える","文字数・バイト数の上限ちょうどは通し、超えた時だけ誤りにする","BOM の無い UTF-8 以外のファイルは ValueError にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリに書いて、終わりに消す"}}
import os
import tempfile
import unittest

import preflight


class PreflightEdgeTest(unittest.TestCase):
    # {"責務":{"setUp":"一時ディレクトリを作る"},"処理":["テストごとに空のフォルダを用意する"],"副作用":{"ファイル":"一時ディレクトリを作る"}}
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()

    # {"責務":{"tearDown":"一時ディレクトリを消す"},"副作用":{"ファイル":"一時ディレクトリを消す"}}
    def tearDown(self):
        self._dir.cleanup()

    # {"責務":{"_write":"指定の内容を一時ファイルへ書く"},"引数":{"name":"ファイル名","data":"書く内容（bytes）"},"戻り値":"ファイルのパス"}
    def _write(self, name, data):
        path = os.path.join(self._dir.name, name)
        with open(path, "wb") as f:
            f.write(data)
        return path

    # {"責務":{"test_blank_label_is_an_error":"空白だけの正解は阻害する誤りになり、行番号が付く"}}
    def test_blank_label_is_an_error(self):
        path = self._write("d.txt", "a\tよい文\n  \tよい文\n".encode("utf-8"))
        r = preflight.preflight({"dataset": path})
        self.assertFalse(r["ok"])
        self.assertTrue(any("2 行目" in e and "正解" in e for e in r["errors"]))

    # {"責務":{"test_blank_text_is_an_error":"空白だけの文は阻害する誤りになる"}}
    def test_blank_text_is_an_error(self):
        path = self._write("d.txt", b"a\t   \n")
        r = preflight.preflight({"dataset": path})
        self.assertFalse(r["ok"])
        self.assertTrue(any("文が空" in e for e in r["errors"]))

    # {"責務":{"test_whitespace_only_lines_are_skipped":"空白だけの行は行数に数えず、形式の誤りにもしない"}}
    def test_whitespace_only_lines_are_skipped(self):
        path = self._write("d.txt", b"a\tx\n   \n\na\ty\n")
        r = preflight.preflight({"dataset": path})
        self.assertTrue(r["ok"])
        self.assertEqual(r["rows"], 2)

    # {"責務":{"test_char_limit_boundary":"2000 字ちょうどは通り、2001 字は誤りになる"}}
    def test_char_limit_boundary(self):
        ok_line = ("a" * preflight.MAX_TEXT_CHARS + "\n").encode()
        ng_line = ("a" * (preflight.MAX_TEXT_CHARS + 1) + "\n").encode()
        self.assertTrue(preflight.preflight({"dataset": self._write("ok.txt", b"x\t" + ok_line[:-1] + b"\n")})["ok"])
        r = preflight.preflight({"dataset": self._write("ng.txt", b"x\t" + ng_line[:-1] + b"\n")})
        self.assertFalse(r["ok"])
        self.assertTrue(any("2000 字" in e for e in r["errors"]))

    # {"責務":{"test_byte_limit_counts_utf8_bytes":"max_bytes は文字数でなく UTF-8 のバイト数で数える"}}
    def test_byte_limit_counts_utf8_bytes(self):
        # 「あ」は 3 バイト。上限 2 では超え、3 では超えない。
        path = self._write("d.txt", "x\tあ\n".encode("utf-8"))
        self.assertFalse(preflight.preflight({"dataset": path, "max_bytes": 2})["ok"])
        self.assertTrue(preflight.preflight({"dataset": path, "max_bytes": 3})["ok"])

    # {"責務":{"test_line_without_tab_is_reported_with_line_number":"タブの無い行は行番号つきで誤りにし、他の行は数え続ける"}}
    def test_line_without_tab_is_reported_with_line_number(self):
        path = self._write("d.txt", b"a\tx\nbroken line\na\ty\n")
        r = preflight.preflight({"dataset": path})
        self.assertFalse(r["ok"])
        self.assertTrue(any("2 行目" in e for e in r["errors"]))
        self.assertEqual(r["labels"], {"a": 2})

    # {"責務":{"test_non_utf8_file_is_invalid":"UTF-8 で読めないファイルは ValueError になる"}}
    def test_non_utf8_file_is_invalid(self):
        path = self._write("d.txt", b"a\t\xff\xfe\n")
        with self.assertRaises(ValueError):
            preflight.preflight({"dataset": path})

    # {"責務":{"test_limits_reject_bool_and_zero":"上限に bool・0・負の数を渡すと ValueError になる"}}
    def test_limits_reject_bool_and_zero(self):
        path = self._write("d.txt", b"a\tx\n")
        for bad in (True, 0, -1):
            with self.assertRaises(ValueError):
                preflight.preflight({"dataset": path, "max_bytes": bad})

    # {"責務":{"test_duplicates_count_extra_copies_only":"重複は 2 個目以降を数え、警告にする"}}
    def test_duplicates_count_extra_copies_only(self):
        path = self._write("d.txt", b"a\tx\na\tx\na\tx\nb\ty\n")
        r = preflight.preflight({"dataset": path})
        self.assertEqual(r["duplicates"], 2)
        self.assertTrue(any("2 個" in w for w in r["warnings"]))


if __name__ == "__main__":
    unittest.main()
