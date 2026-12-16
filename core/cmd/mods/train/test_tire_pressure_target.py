# tire_pressure_target（U5225）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"空気圧の計算、雪の路面の補正、範囲への制限、拒否する入力、結果の形を試験する"}}
import unittest

from tire_pressure_target import tire_pressure_target


class TirePressureTargetTest(unittest.TestCase):
    # {"責務":{"TirePressureTargetTest":"tire_pressure_target の計算結果と拒否する入力を試験する"}}

    # 試験名: 基準の 240 に増分を足し、雪なら 10 下げる
    def test_base_increment_and_snow_adjustment(self):
        # 荷重 0、乗る人 0、一般路面なら基準の 240 そのまま
        result = tire_pressure_target(0, 0, "一般")
        self.assertEqual(result["前輪_kPa"], 240)
        # 乗る人 4 人（+20）で 260
        result = tire_pressure_target(0, 4, "一般")
        self.assertEqual(result["前輪_kPa"], 260)
        # 同じ条件で雪なら 10 下がって 250
        result = tire_pressure_target(0, 4, "雪")
        self.assertEqual(result["前輪_kPa"], 250)
        # 荷重 450 キログラムは 100 キログラムごとに 5 で 4 段、+20
        result = tire_pressure_target(450, 0, "一般")
        self.assertEqual(result["後輪_kPa"], 260)

    # 試験名: 結果は範囲 200〜350 に収まる
    def test_result_is_clamped_to_range(self):
        # 最大の増分でも 350 を超えない
        high = tire_pressure_target(3000, 10, "一般")
        self.assertEqual(high["前輪_kPa"], 350)
        # 雪でも 200 を下回らない（基準の下げは 10 だけなので下限に達する例は無いが、結果は必ず範囲内）
        for riders in range(0, 11):
            for road in ("一般", "雪"):
                value = tire_pressure_target(0, riders, road)["前輪_kPa"]
                self.assertTrue(200 <= value <= 350)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range_inputs(self):
        with self.assertRaises(ValueError):
            tire_pressure_target(-1, 2, "一般")
        with self.assertRaises(ValueError):
            tire_pressure_target(3001, 2, "一般")
        with self.assertRaises(ValueError):
            tire_pressure_target(100, -1, "一般")
        with self.assertRaises(ValueError):
            tire_pressure_target(100, 11, "一般")
        with self.assertRaises(ValueError):
            tire_pressure_target(100, 2.5, "一般")

    # 試験名: 未知の路面、真偽値や文字列の入力は ValueError
    def test_rejects_unknown_road_and_non_numeric(self):
        with self.assertRaises(ValueError):
            tire_pressure_target(100, 2, "砂利")
        with self.assertRaises(ValueError):
            tire_pressure_target(True, 2, "一般")
        with self.assertRaises(ValueError):
            tire_pressure_target("100", 2, "一般")

    # 試験名: 結果の単位（キロパスカル）と表示の形を確かめる
    def test_result_shape_and_display(self):
        result = tire_pressure_target(0, 4, "一般")
        self.assertEqual(set(result.keys()), {"前輪_kPa", "後輪_kPa", "表示"})
        self.assertIsInstance(result["前輪_kPa"], int)
        self.assertEqual(result["表示"], "前輪 260 / 後輪 260 キロパスカル")


if __name__ == "__main__":
    unittest.main()
