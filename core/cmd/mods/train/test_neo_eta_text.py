# neo_eta_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"残り分数の切り上げ、残り 0 歩の扱い、不正な入力の拒否を試験する"}}
import unittest

from neo_eta_text import eta_minutes


class EtaMinutesTest(unittest.TestCase):
    # {"責務":{"EtaMinutesTest":"eta_minutes の正常な計算と、拒否する入力を試験する"}}

    # 試験名: 残りの秒数を分に直し、端数を切り上げて返す
    def test_rounds_up_to_minutes(self):
        # 10 歩 × 6.0 秒 = 60 秒 = ちょうど 1 分
        self.assertEqual(eta_minutes(10, 6.0), 1)
        # 10 歩 × 6.1 秒 = 61 秒 は 2 分へ切り上げ
        self.assertEqual(eta_minutes(10, 6.1), 2)

    # 試験名: 残りが 0 歩なら、秒数によらず 0 分を返す
    def test_zero_steps_is_zero(self):
        self.assertEqual(eta_minutes(0, 2.5), 0)
        self.assertEqual(eta_minutes(0, 1), 0)

    # 試験名: 整数の秒数も受け付け、切り上げを正しく行う
    def test_int_seconds_accepted(self):
        # 30 歩 × 2 秒 = 60 秒 = 1 分
        self.assertEqual(eta_minutes(30, 2), 1)
        # 31 歩 × 2 秒 = 62 秒 は 2 分
        self.assertEqual(eta_minutes(31, 2), 2)

    # 試験名: 残りの歩数が負なら ValueError、float なら TypeError にする
    def test_rejects_negative_and_float_steps(self):
        with self.assertRaises(ValueError):
            eta_minutes(-1, 2.0)
        with self.assertRaises(TypeError):
            eta_minutes(1.0, 2.0)
        with self.assertRaises(TypeError):
            eta_minutes(True, 2.0)

    # 試験名: 秒数が 0 以下・NaN・無限大なら ValueError、型違いは TypeError にする
    def test_rejects_bad_seconds(self):
        with self.assertRaises(ValueError):
            eta_minutes(10, 0)
        with self.assertRaises(ValueError):
            eta_minutes(10, -1.0)
        with self.assertRaises(ValueError):
            eta_minutes(10, float("nan"))
        with self.assertRaises(ValueError):
            eta_minutes(10, float("inf"))
        with self.assertRaises(TypeError):
            eta_minutes(10, True)
        with self.assertRaises(TypeError):
            eta_minutes(10, "6")


if __name__ == "__main__":
    unittest.main()
