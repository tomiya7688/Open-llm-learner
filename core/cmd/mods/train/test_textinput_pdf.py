#!/usr/bin/env python3
# PDF（テキスト）の入力（U1604）の試験。拡張子の種類、命令からの文字の取り出し、エスケープ、拒否の規則を確かめる。
# {"責務":{"TextInputPdfTest":"標準ライブラリだけで作った最小の PDF から、文字が正しく取れることと、読めない PDF が拒否されることを確かめる"},
#  "処理":["拡張子の種類を見る","Tj・TJ・改行・エスケープの読み取りを見る","FlateDecode 以外の中身が飛ばされることを見る","%PDF でない・暗号化・文字なしが ValueError になることを見る","フォルダから text の絞り込みで PDF が残ることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textinput  # noqa: E402
import trainer  # noqa: E402


def stream_object(num, content, flate=True):
    # {"責務":{"stream_object":"PDF の一つの間接オブジェクト（stream）のバイト列を作る"},
    #  "処理":["flate なら内容を zlib で圧縮し、辞書に /Filter /FlateDecode を付ける","それ以外は無圧縮で、辞書に /Filter /ASCIIHexDecode を付ける"],
    #  "引数":{"num":"オブジェクト番号","content":"命令のバイト列","flate":"True なら FlateDecode で圧縮する"},
    #  "戻り値":{"obj":"オブジェクトのバイト列"},
    #  "副作用":{"ファイル":"なし"}}
    if flate:
        data, filt = zlib.compress(content), b"/Filter /FlateDecode"
    else:
        data, filt = content, b"/Filter /ASCIIHexDecode"
    dic = b"<< /Length %d %s >>" % (len(data), filt)
    return b"%d 0 obj\n" % num + dic + b"\nstream\n" + data + b"\nendstream\nendobj\n"


def make_pdf(*objects):
    # {"責務":{"make_pdf":"ヘッダー・stream のオブジェクト・終わりの印を並べて、最小の PDF のバイト列を作る"},
    #  "処理":["%PDF-1.4 の見出し行を付ける","渡されたオブジェクトを順に続ける","%EOF で終える"],
    #  "引数":{"objects":"stream_object の戻り値の並び"},
    #  "戻り値":{"pdf":"PDF のバイト列"},
    #  "副作用":{"ファイル":"なし"}}
    return b"%PDF-1.4\n" + b"".join(objects) + b"%EOF\n"


MINIMAL = b"BT /F1 12 Tf 72 700 Td (\xe3\x81\x93\xe3\x82\x93\xe3\x81\xab\xe3\x81\xa1\xe3\x81\xaf) Tj T* (world) Tj ET"


class TextInputPdfTest(unittest.TestCase):
    # {"責務":{"TextInputPdfTest":"PDF（テキスト）の入力の規則を確かめる"},"処理":["種類と取り出しを見る","拒否の規則を見る"],"引数":[],"戻り値":[]}

    def test_extensions_map_to_pdf_kind(self):
        # .pdf は大文字でも pdf の種類になり、フォルダの絞り込みでは text として扱う
        self.assertEqual(textinput.accepted_kind("a.pdf"), "pdf")
        self.assertEqual(textinput.accepted_kind("docs/A.PDF"), "pdf")
        self.assertEqual(textinput.folder_kind("pdf"), "text")
        self.assertEqual(textinput.folder_kind("markdown"), "markdown")

    def test_minimal_pdf_gives_lines(self):
        # Td の後の Tj と T* の後の Tj が、それぞれ別の行になる
        pdf = make_pdf(stream_object(1, MINIMAL))
        out = textinput.normalize(pdf, textinput.accepted_kind("a.pdf"))
        self.assertEqual(out, "こんにちは\nworld\n".encode("utf-8"))

    def test_tj_array_is_joined(self):
        # TJ の配列の中の文字列を連結し、数値（字間）は読まない
        pdf = make_pdf(stream_object(1, b"BT [(Hel) -20 (lo)] TJ ET"))
        self.assertEqual(textinput._pdf_text(pdf), "Hello")

    def test_quote_operator_starts_new_line(self):
        # ' は改行してから文字を出す
        pdf = make_pdf(stream_object(1, b"BT (one) Tj (two) ' ET"))
        self.assertEqual(textinput._pdf_text(pdf), "one\ntwo")

    def test_escapes_are_decoded(self):
        # \( \) \\ と \n と 8 進数（\101 は A）を解く
        pdf = make_pdf(stream_object(1, rb"BT (a\(b\)c\\d\101) Tj ET"))
        self.assertEqual(textinput._pdf_text(pdf), "a(b)c\\dA")

    def test_nested_parentheses_are_kept(self):
        # 入れ子の括弧は、エスケープしていなくても中身として残る
        pdf = make_pdf(stream_object(1, b"BT (x(y)z) Tj ET"))
        self.assertEqual(textinput._pdf_text(pdf), "x(y)z")

    def test_non_flate_stream_is_skipped(self):
        # FlateDecode 以外の中身は読まず、FlateDecode の中身だけを使う
        pdf = make_pdf(
            stream_object(1, b"BT (hidden) Tj ET", flate=False),
            stream_object(2, b"BT (shown) Tj ET"),
        )
        self.assertEqual(textinput._pdf_text(pdf), "shown")

    def test_non_pdf_is_refused(self):
        # %PDF で始まらないものは ValueError
        with self.assertRaises(ValueError):
            textinput.normalize(b"plain text", "pdf")

    def test_encrypted_pdf_is_refused(self):
        # /Encrypt を含む PDF は暗号化として ValueError
        pdf = make_pdf(stream_object(1, MINIMAL)) + b"trailer << /Encrypt 9 0 R >>\n"
        with self.assertRaises(ValueError):
            textinput.normalize(pdf, "pdf")

    def test_pdf_without_text_is_refused(self):
        # 文字が一つも無い（空の BT ET だけの）PDF は ValueError（画像だけ・スキャンに当たる）
        pdf = make_pdf(stream_object(1, b"BT ET"))
        with self.assertRaises(ValueError):
            textinput.normalize(pdf, "pdf")

    def test_folder_keeps_pdf_under_text_filter(self):
        # dataset_kinds が text のとき、フォルダの中の PDF は残り、txt と一緒に連結される
        pdf = make_pdf(stream_object(1, MINIMAL))
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.pdf").write_bytes(pdf)
            (Path(d) / "b.txt").write_bytes(b"txt body\n")
            raw = trainer.read_dataset_bytes(d, kinds={"text"})
        self.assertEqual(raw, "こんにちは\nworld\n".encode("utf-8") + b"\n" + b"txt body\n")


if __name__ == "__main__":
    unittest.main()
