# running_pace_target（U5221）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"一キロメートルあたりのペースの計算、拒否する入力、表示の形を試験する"}}
import unittest

from running_pace_target import running_pace_target


class RunningPaceTargetTest(unittest.TestCase):
    # {"責務":{"RunningPaceTargetTest":"running_pace_target の計算結果と拒否する入力を試験する"}}

    # 試験名: 目標の秒数を距離で割り、秒単位で切り捨てる
    def test_pace_is_target_seconds_divided_and_floored(self):
        # 10 キロを 50 分ちょうどで走ると、一キロは 300 秒（5 分）
        result = running_pace_target(10, 50, 0)
        self.assertEqual(result["分"], 5)
        self.assertEqual(result["秒"], 0)
        # 3 キロを 10 分 0 秒で走ると、一キロは 200 秒ちょうど
        result = running_pace_target(3, 10, 0)
        self.assertEqual((result["分"], result["秒"]), (3, 20))
        # 7 キロを 30 分 0 秒で走ると 257.14… 秒で、切り捨てて 4 分 17 秒
        result = running_pace_target(7, 30, 0)
        self.assertEqual((result["分"], result["秒"]), (4, 17))

    # 試験名: 秒の部分も目標の合計に入る
    def test_seconds_are_added_to_target(self):
        # 5 キロを 25 分 30 秒で走ると、1530 秒を 5 で割って 306 秒（5 分 06 秒）
        result = running_pace_target(5, 25, 30)
        self.assertEqual((result["分"], result["秒"]), (5, 6))

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range_inputs(self):
        with self.assertRaises(ValueError):
            running_pace_target(0, 30, 0)
        with self.assertRaises(ValueError):
            running_pace_target(-1, 30, 0)
        with self.assertRaises(ValueError):
            running_pace_target(5, -1, 0)
        with self.assertRaises(ValueError):
            running_pace_target(5, 30, 60)
        with self.assertRaises(ValueError):
            running_pace_target(5, 30, -5)
        with self.assertRaises(ValueError):
            running_pace_target(5, 0, 0)
        with self.assertRaises(ValueError):
            running_pace_target(5, 1.5, 0)

    # 試験名: 真偽値や文字列の入力は ValueError
    def test_rejects_non_numeric_inputs(self):
        with self.assertRaises(ValueError):
            running_pace_target(True, 30, 0)
        with self.assertRaises(ValueError):
            running_pace_target(5, "30", 0)

    # 試験名: 結果の単位（分と秒）と表示の形を確かめる
    def test_display_form_uses_minutes_seconds_per_km(self):
        result = running_pace_target(10, 50, 0)
        self.assertEqual(result["表示"], "5分00秒/km")
        result = running_pace_target(3, 10, 0)
        self.assertEqual(result["表示"], "3分20秒/km")


if __name__ == "__main__":
    unittest.main()
