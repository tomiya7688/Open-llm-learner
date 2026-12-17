# neo_profile_name_check の試験。正しい名前の通過と問題のある名前の検出・拒否を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_profile_name_check import check_profile_name


# {"責務":{"CheckProfileNameTest":"check_profile_name の正常・問題検出・型違いの拒否を確かめる"}}
class CheckProfileNameTest(unittest.TestCase):
    # 正常: 普通の名前は ok で問題が無い
    def test_normal_name_is_ok(self):
        self.assertEqual(check_profile_name("Tomiya"), {"ok": True, "problems": []})

    # 正常: ちょうど 30 文字は上限内なので ok
    def test_exactly_30_chars_is_ok(self):
        self.assertEqual(check_profile_name("a" * 30), {"ok": True, "problems": []})

    # 拒否: 空と空白だけの名前は「空」の問題になる
    def test_empty_and_blank_are_rejected(self):
        self.assertFalse(check_profile_name("")["ok"])
        self.assertFalse(check_profile_name("   ")["ok"])
        self.assertEqual(len(check_profile_name("   ")["problems"]), 1)

    # 拒否: 31 文字と制御文字を含む名前は問題が入る
    def test_too_long_and_control_char_are_rejected(self):
        long_result = check_profile_name("a" * 31)
        self.assertFalse(long_result["ok"])
        self.assertEqual(len(long_result["problems"]), 1)
        control_result = check_profile_name("ab\ncd")
        self.assertFalse(control_result["ok"])
        self.assertEqual(len(control_result["problems"]), 1)

    # 拒否: str 以外は TypeError
    def test_non_str_rejected(self):
        with self.assertRaises(TypeError):
            check_profile_name(None)
        with self.assertRaises(TypeError):
            check_profile_name(123)


if __name__ == "__main__":
    unittest.main()
