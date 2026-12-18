# 判断: 純粋関数。副作用なし。
# neo_glossary_entry_text（U9075）の試験。正常系・境界・型エラーを確かめる。
import unittest

from neo_glossary_entry_text import neo_glossary_entry_text


class TestNeoGlossaryEntryText(unittest.TestCase):
    # 正常系: 「用語: 説明」の形に並べる
    def test_normal(self):
        self.assertEqual(neo_glossary_entry_text("用語", "説明"), "用語: 説明")

    # 境界: 1 字ずつの用語と説明は通し、空と空白だけは ValueError
    def test_boundary(self):
        self.assertEqual(neo_glossary_entry_text("a", "b"), "a: b")
        self.assertRaises(ValueError, neo_glossary_entry_text, "", "説明")
        self.assertRaises(ValueError, neo_glossary_entry_text, "用語", " ")

    # 型エラー: 文字列以外と bool は TypeError（型の誤りは空の判定より先に出す）
    def test_type_error(self):
        self.assertRaises(TypeError, neo_glossary_entry_text, None, "説明")
        self.assertRaises(TypeError, neo_glossary_entry_text, "用語", 1)
        self.assertRaises(TypeError, neo_glossary_entry_text, True, "説明")
        self.assertRaises(TypeError, neo_glossary_entry_text, "", None)


if __name__ == "__main__":
    unittest.main()
