# detect_structured_format の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"形式名の判定（json・xml・csv・markdown_table・latex・code・plain）と空の入力を試験する"}}
import unittest

from detect_structured_format import detect_structured_format


class DetectStructuredFormatTest(unittest.TestCase):
    # {"責務":{"DetectStructuredFormatTest":"detect_structured_format の正常・壊れた・空の入力を試験する"}}

    # 正常な例: 各形式の判定名が期待どおり返る
    def test_each_format_is_detected(self):
        cases = {
            '{"a": [1, 2]}': "json",
            "<root><a>1</a></root>": "xml",
            "| a | b |\n|---|---|\n| 1 | 2 |\n": "markdown_table",
            "a,b,c\n1,2,3\n4,5,6": "csv",
            "\\begin{document}x\\end{document}": "latex",
            "hello world": "plain",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(detect_structured_format(text)["形式"], expected)

    # 正常な例: 記号の割合が高い文字列は code と判定する
    def test_symbol_heavy_text_is_code(self):
        result = detect_structured_format("x=a[i]+b[j]*(c-d)/{e:1};")
        self.assertEqual(result["形式"], "code")
        self.assertEqual(result["理由"], "記号の割合が高い")

    # 壊れた例: 閉じ忘れのあるタグは xml と判定しない
    def test_broken_xml_is_not_xml(self):
        result = detect_structured_format("<root><a></root>")
        self.assertNotEqual(result["形式"], "xml")

    # 壊れた例: 列数の違う表は markdown_table と判定しない
    def test_broken_markdown_table_is_not_table(self):
        result = detect_structured_format("| a | b |\n|---|---|\n| 1 |\n")
        self.assertNotEqual(result["形式"], "markdown_table")

    # 空の入力: 判定名は plain で、理由は空の入力
    def test_empty_input_is_plain(self):
        self.assertEqual(detect_structured_format("   "), {"形式": "plain", "理由": "空の入力"})

    # 不正な型は ValueError
    def test_non_string_raises(self):
        with self.assertRaises(ValueError):
            detect_structured_format(None)


if __name__ == "__main__":
    unittest.main()
