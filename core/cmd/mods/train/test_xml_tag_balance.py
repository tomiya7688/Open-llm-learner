# xml_tag_balance の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"XML・HTML のタグの対応、空要素、コメントの無視、不一致の位置と判定名を試験する"}}
import unittest

from xml_tag_balance import xml_tag_balance


class XmlTagBalanceTest(unittest.TestCase):
    # {"責務":{"XmlTagBalanceTest":"xml_tag_balance の正常・壊れた・空の入力を試験する"}}

    # 正常な例: 入れ子のタグと空要素が対応し、タグ数を数える
    def test_nested_tags_match(self):
        result = xml_tag_balance('<root><a x="1/">t</a><br/></root>')
        self.assertEqual(result["判定"], "一致")
        self.assertIsNone(result["位置"])
        self.assertEqual(result["タグ数"], 5)

    # 正常な例: コメントの中のタグは読まない
    def test_tags_in_comment_are_ignored(self):
        result = xml_tag_balance("<a><!-- <b> --></a>")
        self.assertEqual(result["判定"], "一致")

    # 壊れた例: 閉じ忘れは、最初に開いたままのタグの位置で不一致
    def test_unclosed_tag_reports_its_position(self):
        result = xml_tag_balance("<a><b></b>")
        self.assertEqual(result["判定"], "不一致")
        self.assertEqual(result["位置"], 0)
        self.assertEqual(result["名前"], "a")

    # 壊れた例: 対応しない閉じタグは、その位置と名前で不一致
    def test_mismatched_closing_tag_reports_its_position(self):
        result = xml_tag_balance("<a></b>")
        self.assertEqual(result["判定"], "不一致")
        self.assertEqual(result["位置"], 3)
        self.assertEqual(result["名前"], "b")

    # 壊れた例: 開始タグの無い閉じタグは不一致
    def test_orphan_closing_tag_is_mismatch(self):
        result = xml_tag_balance("</a>")
        self.assertEqual(result["判定"], "不一致")
        self.assertEqual(result["位置"], 0)

    # 空の入力: タグが無いので一致（タグ数 0）
    def test_empty_input_is_match_with_zero_tags(self):
        result = xml_tag_balance("")
        self.assertEqual(result, {"判定": "一致", "位置": None, "名前": None, "タグ数": 0, "理由": "タグは対応している"})

    # 不正な型は ValueError
    def test_non_string_raises(self):
        with self.assertRaises(ValueError):
            xml_tag_balance(12)


if __name__ == "__main__":
    unittest.main()
