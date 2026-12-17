# xml_special_char_check の試験。正常な例・壊れた例・空の入力の 3 点と、戻り値の型と判定名を確かめる。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xml_special_char_check as m  # noqa: E402


# {
#   "責務": {"XmlSpecialCharCheckTest": "生の & と < の検査の結果を確かめる"},
#   "処理": ["正常な XML は ok を返す", "生の & と < は位置つきで返す", "空の入力は ok を返す", "戻り値の型と判定名を確かめる"],
#   "引数": {},
#   "戻り値": {},
#   "副作用": {}
# }
class XmlSpecialCharCheckTest(unittest.TestCase):
    # 正常な例: 有効な実体参照・タグ・CDATA だけなら ok になる
    def test_valid_xml_is_ok(self):
        out = m.xml_special_char_check("<a x=\"1\">R&amp;D &#65; &#x41;</a><![CDATA[a < b & c]]>")
        self.assertEqual(out, {"verdict": "ok", "issues": []})

    # 壊れた例: 生の & と、タグでない < を位置つきで返す
    def test_raw_ampersand_and_lt_are_reported(self):
        out = m.xml_special_char_check("a & b < c")
        self.assertEqual(out["verdict"], "invalid")
        self.assertEqual(out["issues"], [{"char": "&", "index": 2}, {"char": "<", "index": 6}])

    # 壊れた例: 閉じていない < は生の < として返す
    def test_unterminated_tag_is_reported(self):
        out = m.xml_special_char_check("<a")
        self.assertEqual(out, {"verdict": "invalid", "issues": [{"char": "<", "index": 0}]})

    # 空の入力: 空の文字列は ok で、問題の一覧も空になる
    def test_empty_input_is_ok(self):
        self.assertEqual(m.xml_special_char_check(""), {"verdict": "ok", "issues": []})

    # 戻り値の型と判定名の文言を確かめる
    def test_return_type_and_verdict_labels(self):
        out = m.xml_special_char_check("&")
        self.assertIsInstance(out, dict)
        self.assertIsInstance(out["issues"], list)
        self.assertIsInstance(out["issues"][0]["index"], int)
        self.assertIn(out["verdict"], ("ok", "invalid"))

    # 型の誤りは TypeError で拒否する
    def test_non_string_is_refused(self):
        with self.assertRaises(TypeError):
            m.xml_special_char_check(None)


if __name__ == "__main__":
    unittest.main()
