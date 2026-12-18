# 判断: 純粋関数。副作用なし。
# neo_glossary_term_check（U9074）の試験。正常系・境界・型エラーを確かめる。
import unittest

from neo_glossary_term_check import neo_glossary_term_check

_INVALID = {"ok": False, "problems": ["用語が不正"]}


class TestNeoGlossaryTermCheck(unittest.TestCase):
    # 正常系: 空でない短い用語は ok
    def test_normal(self):
        self.assertEqual(neo_glossary_term_check("用語"), {"ok": True, "problems": []})

    # 境界: 30 字はちょうど許し、31 字は problems に入る
    def test_boundary(self):
        self.assertTrue(neo_glossary_term_check("あ" * 30)["ok"])
        self.assertEqual(neo_glossary_term_check("あ" * 31), _INVALID)
        self.assertEqual(neo_glossary_term_check(""), _INVALID)
        self.assertEqual(neo_glossary_term_check("  "), _INVALID)

    # 型エラー: 文字列以外と bool は TypeError
    def test_type_error(self):
        for bad in (None, 1, True, ["用語"]):
            with self.assertRaises(TypeError):
                neo_glossary_term_check(bad)


if __name__ == "__main__":
    unittest.main()
