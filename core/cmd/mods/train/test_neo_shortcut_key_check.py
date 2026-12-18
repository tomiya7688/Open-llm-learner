# 判断: 純粋関数。副作用なし。
import unittest

from neo_shortcut_key_check import neo_shortcut_key_check


class TestNeoShortcutKeyCheck(unittest.TestCase):
    # 正常系: 修飾キーと英数字の組み合わせは ok
    def test_normal(self):
        self.assertEqual(neo_shortcut_key_check("ctrl+shift+s"), {"ok": True, "problems": []})

    # 境界: 修飾キー無しの英数字 1 文字も ok
    def test_single_key(self):
        self.assertTrue(neo_shortcut_key_check("1")["ok"])

    # 境界: 大文字と前後の空白は小文字・空白除去後に判定する
    def test_case_and_spaces(self):
        self.assertTrue(neo_shortcut_key_check("  Ctrl+S ")["ok"])

    # 異常系: 空、修飾キーだけ、空の部品、記号、未知の語は不正
    def test_invalid(self):
        for bad in ("", "   ", "ctrl", "ctrl+shift", "ctrl++s", "ctrl+%", "ctrl+enter!"):
            result = neo_shortcut_key_check(bad)
            self.assertFalse(result["ok"], bad)
            self.assertEqual(result["problems"], ["割り当てが不正"])

    # 型エラー: str 以外は TypeError
    def test_type_error(self):
        for bad in (None, 1, ["ctrl", "s"], True):
            with self.assertRaises(TypeError):
                neo_shortcut_key_check(bad)


if __name__ == "__main__":
    unittest.main()
