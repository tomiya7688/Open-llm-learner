# neo_reply_speed_text の試験。速さの区分ごとの表示、境界値、型違いと範囲外の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_reply_speed_text import reply_speed_text


# {"責務": {"ReplySpeedTextTest": "reply_speed_text の区分ごとの表示と、型違い・範囲外の拒否を確かめる"}, "処理": ["「速い」「普通」「遅い」の各区分を確かめる", "区分の境界（10 と 50）を確かめる", "型違い（bool を含む）と範囲外で例外になることを確かめる"]}
class ReplySpeedTextTest(unittest.TestCase):
    # 正常: 50 トークン/秒は「速い」になる
    def test_fifty_is_fast(self):
        self.assertEqual(reply_speed_text(50.0), "速い")

    # 正常: 100 トークン/秒は「速い」になる
    def test_hundred_is_fast(self):
        self.assertEqual(reply_speed_text(100.0), "速い")

    # 正常: 49.99 は「普通」になる
    def test_just_below_fifty_is_normal(self):
        self.assertEqual(reply_speed_text(49.99), "普通")

    # 正常: 10 は「普通」になる
    def test_ten_is_normal(self):
        self.assertEqual(reply_speed_text(10.0), "普通")

    # 正常: 25.5 は「普通」になる
    def test_middle_is_normal(self):
        self.assertEqual(reply_speed_text(25.5), "普通")

    # 正常: 9.99 は「遅い」になる
    def test_just_below_ten_is_slow(self):
        self.assertEqual(reply_speed_text(9.99), "遅い")

    # 正常: 0 は「遅い」になる
    def test_zero_is_slow(self):
        self.assertEqual(reply_speed_text(0.0), "遅い")

    # 正常: int の 60 は「速い」になる
    def test_int_sixty_is_fast(self):
        self.assertEqual(reply_speed_text(60), "速い")

    # 拒否: 負の速さは ValueError になる
    def test_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            reply_speed_text(-0.1)

    # 拒否: 負の整数も ValueError になる
    def test_negative_int_is_rejected(self):
        with self.assertRaises(ValueError):
            reply_speed_text(-5)

    # 拒否: NaN は ValueError になる
    def test_nan_is_rejected(self):
        with self.assertRaises(ValueError):
            reply_speed_text(float("nan"))

    # 拒否: 無限大は ValueError になる
    def test_inf_is_rejected(self):
        with self.assertRaises(ValueError):
            reply_speed_text(float("inf"))

    # 拒否: bool は TypeError になる
    def test_bool_is_rejected(self):
        with self.assertRaises(TypeError):
            reply_speed_text(False)

    # 拒否: 文字列は TypeError になる
    def test_str_is_rejected(self):
        with self.assertRaises(TypeError):
            reply_speed_text("10")

    # 拒否: None は TypeError になる
    def test_none_is_rejected(self):
        with self.assertRaises(TypeError):
            reply_speed_text(None)

    # 拒否: リストは TypeError になる
    def test_list_is_rejected(self):
        with self.assertRaises(TypeError):
            reply_speed_text([10.0])


if __name__ == "__main__":
    unittest.main()
