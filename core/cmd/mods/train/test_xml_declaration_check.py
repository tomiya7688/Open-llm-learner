# xml_declaration_check の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"先頭の宣言の有無、先頭以外の宣言、空と非文字列の扱いを試験する"}}
import unittest

from xml_declaration_check import xml_declaration_check


class XmlDeclarationCheckTest(unittest.TestCase):
    # {"責務":{"XmlDeclarationCheckTest":"xml_declaration_check の正常・壊れた・空の入力を試験する"}}

    # 正常な例: 先頭に宣言があれば真
    def test_declaration_at_start_passes(self):
        result = xml_declaration_check('<?xml version="1.0" encoding="UTF-8"?><root/>')
        self.assertEqual(result, {"ok": True, "has_declaration": True})

    # 壊れた例: 宣言が先頭に無ければ偽（空白で始まる場合も含む）
    def test_declaration_not_at_start_fails(self):
        result = xml_declaration_check('  <?xml version="1.0"?><root/>')
        self.assertEqual(result, {"ok": False, "has_declaration": False})

    # 壊れた例: 宣言の無い XML は偽
    def test_missing_declaration_fails(self):
        result = xml_declaration_check("<root><a/></root>")
        self.assertFalse(result["has_declaration"])

    # 空の入力は ValueError
    def test_empty_input_raises_value_error(self):
        with self.assertRaises(ValueError):
            xml_declaration_check("")

    # 不正な型は TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            xml_declaration_check(None)


if __name__ == "__main__":
    unittest.main()
