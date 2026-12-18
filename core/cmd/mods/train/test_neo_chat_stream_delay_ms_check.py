# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_stream_delay_ms_check import neo_chat_stream_delay_ms_check


class TestNeoChatStreamDelayMsCheck(unittest.TestCase):
    # 正常系: 範囲内の値は ok になる
    def test_normal(self):
        self.assertEqual(neo_chat_stream_delay_ms_check(100), {"ok": True, "problems": []})

    # 境界: 両端の 0 と 500 は ok、その外側は問題になる
    def test_boundary(self):
        self.assertTrue(neo_chat_stream_delay_ms_check(0)["ok"])
        self.assertTrue(neo_chat_stream_delay_ms_check(500)["ok"])
        self.assertEqual(neo_chat_stream_delay_ms_check(-1)["problems"], ["間隔が範囲外"])
        self.assertEqual(neo_chat_stream_delay_ms_check(501)["problems"], ["間隔が範囲外"])

    # 型エラー: bool と文字列、float は TypeError
    def test_type_error(self):
        for bad in (True, "100", 1.0, None):
            with self.assertRaises(TypeError):
                neo_chat_stream_delay_ms_check(bad)


if __name__ == "__main__":
    unittest.main()
