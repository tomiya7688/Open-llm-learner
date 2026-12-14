#!/usr/bin/env python3
# Word（.docx）の入力（U1701）の試験。種類の判定、段落の文字の並び、壊れたファイル・DTD・部品の欠落・上限の拒否を確かめる。
# {"責務":{"TextInputDocxTest":"Word の入力の規則を確かめる"},
#  "処理":["拡張子の種類と folder_kind の読み替えを見る","段落の文字が段落ごとに改行で並ぶことを見る","空の段落が一つの空行にまとまることを見る","壊れた zip・DTD・word/document.xml の欠落を拒否することを見る","展開後の上限を、定数を差し替えて確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（メモリ上の zip を使う）"}}
import io
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textinput  # noqa: E402

CONTENT_TYPES = ('<?xml version="1.0" encoding="UTF-8"?>'
                 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
W_OPEN = ('<?xml version="1.0" encoding="UTF-8"?>'
          '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>')
W_CLOSE = '</w:body></w:document>'


def para(*runs):
    # {"責務":{"para":"段落（w:p）の XML の文字列を作る"},
    #  "処理":["各 run を w:r > w:t として並べる","run が無ければ空の段落になる"],
    #  "引数":{"runs":"段落の中の文字列（run ごとに一つ）"},
    #  "戻り値":{"xml":"w:p の XML の文字列"},"副作用":{"ファイル":"なし"}}
    inner = "".join(f'<w:r><w:t>{r}</w:t></w:r>' for r in runs)
    return f'<w:p>{inner}</w:p>'


def make_docx(body_xml, document=None):
    # {"責務":{"make_docx":"最小の .docx（zip）を、メモリ上に作る"},
    #  "処理":["[Content_Types].xml を入れる","word/document.xml に本文の XML を入れる（document が与えられればそれを使う）"],
    #  "引数":{"body_xml":"w:body の中身の XML","document":"word/document.xml の全文。None なら body_xml から作る（None 以外なら body_xml は使わない）"},
    #  "戻り値":{"data":"zip のバイト列"},"副作用":{"ファイル":"なし"}}
    if document is None:
        document = W_OPEN + body_xml + W_CLOSE
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES)
        zf.writestr("word/document.xml", document)
    return buf.getvalue()


class TextInputDocxTest(unittest.TestCase):
    # {"責務":{"TextInputDocxTest":"Word の入力の規則を確かめる"},"処理":["種類と段落の読み方を見る"],"引数":[],"戻り値":[]}

    def test_docx_extension_maps_to_docx_and_folder_kind_to_text(self):
        # .docx は docx、大文字の .DOCX も docx。folder_kind では text になる（PDF と同じ扱い）
        self.assertEqual(textinput.accepted_kind("report.docx"), "docx")
        self.assertEqual(textinput.accepted_kind("report.DOCX"), "docx")
        self.assertEqual(textinput.folder_kind("docx"), "text")
        self.assertEqual(textinput.folder_kind("pdf"), "text")
        self.assertEqual(textinput.folder_kind("markdown"), "markdown")

    def test_paragraphs_are_joined_by_newlines(self):
        # 段落の文字は run を連結し、段落ごとに改行で並ぶ。最後は改行一つ
        body = para("一つ目", "の文") + para("二つ目")
        out = textinput.normalize(make_docx(body), "docx")
        self.assertIsInstance(out, bytes)
        self.assertEqual(out.decode("utf-8"), "一つ目の文\n二つ目\n")

    def test_empty_paragraphs_become_one_blank_line(self):
        # 連続する空の段落は一つの空行にまとめ、末尾の空行は取る
        body = para("A") + para() + para() + para("B") + para() + para()
        out = textinput.normalize(make_docx(body), "docx")
        self.assertEqual(out.decode("utf-8"), "A\n\nB\n")

    def test_no_paragraphs_gives_empty_text(self):
        # 段落が無い文書は空の文字になる
        out = textinput.normalize(make_docx(""), "docx")
        self.assertEqual(out, b"")

    def test_broken_zip_is_rejected(self):
        # zip として開けないものは ValueError
        with self.assertRaises(ValueError):
            textinput.normalize(b"not a zip file", "docx")

    def test_missing_document_xml_is_rejected(self):
        # word/document.xml が無い zip は ValueError
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("[Content_Types].xml", CONTENT_TYPES)
        with self.assertRaises(ValueError):
            textinput.normalize(buf.getvalue(), "docx")

    def test_dtd_is_rejected(self):
        # DTD を含む document.xml は、外部の実体を読ませないため ValueError
        evil = ('<?xml version="1.0"?><!DOCTYPE w:document [<!ENTITY x SYSTEM "file:///etc/passwd">]>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:body><w:p><w:r><w:t>&x;</w:t></w:r></w:p></w:body></w:document>')
        with self.assertRaises(ValueError):
            textinput.normalize(make_docx("", document=evil), "docx")

    def test_broken_xml_is_rejected(self):
        # 壊れた XML は ValueError
        with self.assertRaises(ValueError):
            textinput.normalize(make_docx("", document=W_OPEN + "<w:p>"), "docx")

    def test_size_limit_uses_replaced_constant(self):
        # 展開後の上限を小さくして、超えたら ValueError、上限以内なら読めることを確かめる
        raw = make_docx(para("短い"))
        original = textinput.MAX_DOCX_BYTES
        try:
            textinput.MAX_DOCX_BYTES = 10
            with self.assertRaises(ValueError):
                textinput.normalize(raw, "docx")
            textinput.MAX_DOCX_BYTES = original
            self.assertEqual(textinput.normalize(raw, "docx").decode("utf-8"), "短い\n")
        finally:
            textinput.MAX_DOCX_BYTES = original


if __name__ == "__main__":
    unittest.main()
