# markdown_link_check の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"空の target の列挙、正常なリンク、空白だけの target、非文字列と空の扱いを試験する"}}
import unittest

from markdown_link_check import markdown_link_check


class MarkdownLinkCheckTest(unittest.TestCase):
    # {"責務":{"MarkdownLinkCheckTest":"markdown_link_check の正常・壊れた・空の入力を試験する"}}

    # 正常な例: target のあるリンクだけなら ok を真とし、列挙は空
    def test_links_with_targets_pass(self):
        result = markdown_link_check("[a](https://example.com) と [b](./b.md)")
        self.assertEqual(result, {"ok": True, "empty_targets": []})

    # 壊れた例: target が空のリンクを全文で列挙する（空白だけの target も空とみなす）
    def test_empty_targets_are_listed(self):
        result = markdown_link_check("[x]() と [y]( ) と [z](ok.md)")
        self.assertFalse(result["ok"])
        self.assertEqual(result["empty_targets"], ["[x]()", "[y]( )"])

    # 壊れた例: 画像の記法の空の target も列挙する（列挙するのは [label](target) の一致部分）
    def test_image_with_empty_target_is_listed(self):
        result = markdown_link_check("![alt]()")
        self.assertEqual(result["empty_targets"], ["[alt]()"])

    # 空の入力は ValueError
    def test_empty_input_raises_value_error(self):
        with self.assertRaises(ValueError):
            markdown_link_check("")

    # 不正な型は TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            markdown_link_check(123)


if __name__ == "__main__":
    unittest.main()
