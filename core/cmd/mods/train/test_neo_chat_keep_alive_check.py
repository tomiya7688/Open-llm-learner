# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_keep_alive_check import neo_chat_keep_alive_check


class NeoChatKeepAliveCheckTest(unittest.TestCase):
    # 正常系: 保持が上限より短ければ ok
    def test_within_limit_is_ok(self):
        self.assertEqual(neo_chat_keep_alive_check(30, 60), {"ok": True, "problems": []})

    # 境界: 上限ちょうどは ok、1 秒超えは「保持が長すぎる」
    def test_limit_boundary(self):
        self.assertTrue(neo_chat_keep_alive_check(60, 60)["ok"])
        result = neo_chat_keep_alive_check(61, 60)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["保持が長すぎる"])

    # 境界: 0 同士は ok
    def test_zero(self):
        self.assertTrue(neo_chat_keep_alive_check(0, 0)["ok"])

    # 型エラー: 片方でも文字列、None、bool は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_keep_alive_check("1", 60)
        with self.assertRaises(TypeError):
            neo_chat_keep_alive_check(1, None)
        with self.assertRaises(TypeError):
            neo_chat_keep_alive_check(True, 60)

    # 境界: 負の値は ValueError
    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_keep_alive_check(-1, 60)
        with self.assertRaises(ValueError):
            neo_chat_keep_alive_check(1, -60)


if __name__ == "__main__":
    unittest.main()
