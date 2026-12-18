# 判断: 純粋関数。副作用なし。
import unittest

from neo_history_title_text import neo_history_title_text


class TestNeoHistoryTitleText(unittest.TestCase):
    # 正常系: 前後の空白を除いた題名を返す
    def test_normal(self):
        self.assertEqual(neo_history_title_text("  学習の記録  "), "学習の記録")

    # 境界: 空・空白のみは「無題」、40 字ちょうどはそのまま、41 字は 40 字＋「…」
    def test_boundary(self):
        self.assertEqual(neo_history_title_text(""), "無題")
        self.assertEqual(neo_history_title_text("   "), "無題")
        exact = "あ" * 40
        self.assertEqual(neo_history_title_text(exact), exact)
        over = "い" * 41
        self.assertEqual(neo_history_title_text(over), "い" * 40 + "…")

    # 型エラー: str 以外は TypeError
    def test_type_error(self):
        for bad in (None, 1, b"abc", ["題"]):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_history_title_text(bad)


if __name__ == "__main__":
    unittest.main()
