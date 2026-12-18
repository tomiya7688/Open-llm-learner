# neo_chat_speed_tps_text（U9280）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"生成の速さの表示文と拒否する入力（型・範囲）を試験する"}
import unittest

from neo_chat_speed_tps_text import neo_chat_speed_tps_text


class NeoChatSpeedTpsTextTest(unittest.TestCase):
    # {"責務":"NeoChatSpeedTpsTextTest":"表示文の結果と拒否する入力を試験する"}

    # 試験名: 小数第 1 位の「N.N トークン/秒」になる
    def test_formats_one_decimal(self):
        self.assertEqual(neo_chat_speed_tps_text(12.34), "12.3 トークン/秒")
        self.assertEqual(neo_chat_speed_tps_text(5.0), "5.0 トークン/秒")

    # 試験名: 0 以下は ValueError
    def test_zero_or_negative_raises_value_error(self):
        for value in (0.0, -1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    neo_chat_speed_tps_text(value)

    # 試験名: NaN と無限大は ValueError
    def test_non_finite_raises_value_error(self):
        for value in (float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    neo_chat_speed_tps_text(value)

    # 試験名: int・bool・str は TypeError
    def test_non_float_raises_type_error(self):
        for value in (3, True, "3.0"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_chat_speed_tps_text(value)


if __name__ == "__main__":
    unittest.main()
