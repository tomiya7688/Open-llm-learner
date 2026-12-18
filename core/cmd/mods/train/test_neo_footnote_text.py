# 判断: 純粋関数。副作用なし。
# neo_footnote_text（U9072）の試験。正常系・境界・型エラーを確かめる。
import unittest

from neo_footnote_text import neo_footnote_text


class TestNeoFootnoteText(unittest.TestCase):
    # 正常系: 補足の文の前に「※ 」を付ける
    def test_normal(self):
        self.assertEqual(neo_footnote_text("注"), "※ 注")

    # 境界: 1 字の文は通し、空と空白だけの文は ValueError
    def test_boundary(self):
        self.assertEqual(neo_footnote_text("a"), "※ a")
        for empty in ("", "   "):
            with self.assertRaises(ValueError):
                neo_footnote_text(empty)

    # 型エラー: 文字列以外は TypeError
    def test_type_error(self):
        for bad in (None, 1, b"x", ["注"]):
            with self.assertRaises(TypeError):
                neo_footnote_text(bad)


if __name__ == "__main__":
    unittest.main()
