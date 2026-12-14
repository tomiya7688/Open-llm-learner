#!/usr/bin/env python3
# Excel（.xlsx）の入力（U1603）の試験。種類の判定、最初のシートの読み方、壊れたファイルと DTD・上限の拒否を確かめる。
# {"責務":{"TextInputXlsxTest":"Excel の入力の規則を確かめる"},
#  "処理":["拡張子の種類を見る","共有文字列・数値・空のセルで列が揃うことを見る","空行が消えることを見る","壊れた zip と DTD を含む XML を拒否することを見る","展開後の上限を、定数を差し替えて確かめる"],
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
WORKBOOK = ('<?xml version="1.0" encoding="UTF-8"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="表1" sheetId="1" r:id="rId1"/></sheets></workbook>')
WORKBOOK_RELS = ('<?xml version="1.0" encoding="UTF-8"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Id="rId1" Type="worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
SHARED = ('<?xml version="1.0" encoding="UTF-8"?>'
          '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          '<si><t>名前</t></si><si><t>値</t></si><si><r><t>リ</t></r><r><t>ッチ</t></r></si></sst>')


def make_xlsx(sheet_rows, shared=SHARED):
    # {"責務":{"make_xlsx":"最小の .xlsx（zip）を、メモリ上に作る"},
    #  "処理":["各部品の XML を入れて zip にする","シートの行の XML を差し込む"],
    #  "引数":{"sheet_rows":"<row> の XML の文字列","shared":"sharedStrings.xml の文字列（None なら入れない）"},
    #  "戻り値":{"data":"zip のバイト列"},"副作用":{"ファイル":"なし"}}
    sheet = ('<?xml version="1.0" encoding="UTF-8"?>'
             '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
             f'<sheetData>{sheet_rows}</sheetData></worksheet>')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES)
        zf.writestr("xl/workbook.xml", WORKBOOK)
        zf.writestr("xl/_rels/workbook.xml.rels", WORKBOOK_RELS)
        zf.writestr("xl/worksheets/sheet1.xml", sheet)
        if shared is not None:
            zf.writestr("xl/sharedStrings.xml", shared)
    return buf.getvalue()


class TextInputXlsxTest(unittest.TestCase):
    # {"責務":{"TextInputXlsxTest":"Excel の入力の規則を確かめる"},"処理":["種類と読み方を見る"],"引数":[],"戻り値":[]}

    def test_xlsx_extension_maps_to_table(self):
        # .xlsx は table、大文字の .XLSX も table になる
        self.assertEqual(textinput.accepted_kind("data.xlsx"), "table")
        self.assertEqual(textinput.accepted_kind("data.XLSX"), "table")

    def test_shared_strings_numbers_and_gaps(self):
        # 共有文字列・数値・空のセルを、列の位置を揃えてタブで結ぶ
        rows = ('<row r="1"><c r="A1" t="s"><v>0</v></c><c r="C1" t="s"><v>1</v></c></row>'
                '<row r="2"><c r="A2"><v>3.5</v></c><c r="B2" t="s"><v>2</v></c></row>')
        out = textinput.normalize(make_xlsx(rows), "table")
        self.assertEqual(out, "名前\t\t値\n3.5\tリッチ\n".encode("utf-8"))

    def test_empty_rows_are_dropped_and_trailing_tabs_removed(self):
        # 全部空の行は消え、末尾の空のセルは取られる。inlineStr も読む
        rows = ('<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1"/></row>'
                '<row r="2"><c r="A2"/><c r="B2"/></row>'
                '<row r="3"><c r="A3" t="inlineStr"><is><t>あ</t></is></c>'
                '<c r="B3"><v>7</v></c></row>')
        out = textinput.normalize(make_xlsx(rows), "table")
        self.assertEqual(out, "名前\nあ\t7\n".encode("utf-8"))

    def test_broken_zip_is_rejected(self):
        # zip でないバイト列は ValueError（入力の誤り）
        with self.assertRaises(ValueError):
            textinput.normalize(b"this is not a zip file", "table")

    def test_doctype_is_rejected(self):
        # DTD を含む XML は、外部の実体を読ませないため ValueError
        evil = ('<?xml version="1.0"?><!DOCTYPE sst [<!ENTITY x SYSTEM "file:///etc/passwd">]>'
                '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                '<si><t>&x;</t></si></sst>')
        with self.assertRaises(ValueError):
            textinput.normalize(make_xlsx('<row r="1"/>', shared=evil), "table")

    def test_size_limit_uses_module_constant(self):
        # 展開後の上限を小さく差し替えると、同じ .xlsx が ValueError になる。戻すと読める
        rows = '<row r="1"><c r="A1"><v>1</v></c></row>'
        data = make_xlsx(rows)
        original = textinput.MAX_XLSX_BYTES
        try:
            textinput.MAX_XLSX_BYTES = 10
            with self.assertRaises(ValueError):
                textinput.normalize(data, "table")
        finally:
            textinput.MAX_XLSX_BYTES = original
        self.assertEqual(textinput.normalize(data, "table"), "1\n".encode("utf-8"))

    def test_missing_shared_strings_is_allowed(self):
        # sharedStrings.xml が無くても、数値だけのシートは読める
        out = textinput.normalize(make_xlsx('<row r="1"><c r="A1"><v>2</v></c></row>', shared=None), "table")
        self.assertEqual(out, "2\n".encode("utf-8"))


if __name__ == "__main__":
    unittest.main()
