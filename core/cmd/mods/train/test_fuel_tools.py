# fuel_tools の試験（U2404）。正常系・境界・不正入力を確かめ、計算式の手計算の値と一致するかを見る。
# {"責務":{"module":"農機の燃料の量と作業時間の換算（fuel_tools）の試験を行う"},
#  "処理":["作業時間の正常系と境界を確かめる","燃料の量の手計算の値と境界を確かめる","面積・能率から燃料の量を求める一連の流れを確かめる","不正入力が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import fuel_tools


# {"責務":{"FuelToolsTest":"fuel_tools の換算関数を unittest で確かめる"},
#  "処理":["作業時間の換算を確かめる","燃料の量の換算を手計算の値で確かめる","不正入力の ValueError を確かめる"],
#  "フィールド":{},
#  "補足":["手計算の値は計算式（出力 × 時間 × 消費率 ÷ 1000 ÷ 密度）から求めた"]}
class FuelToolsTest(unittest.TestCase):
    # {"責務":{"test_work_hours_normal":"面積を能率で割った作業時間を確かめる"},
    #  "処理":["10 ha を 2.5 ha/時 で割ると 4 時間になることを確かめる","3 ha を 0.5 ha/時 で割ると 6 時間になることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_work_hours_normal(self):
        # 手計算: 10 ÷ 2.5 = 4
        self.assertAlmostEqual(fuel_tools.work_hours(10, 2.5), 4.0)
        # 手計算: 3 ÷ 0.5 = 6
        self.assertAlmostEqual(fuel_tools.work_hours(3, 0.5), 6.0)

    # {"責務":{"test_work_hours_boundary":"面積 0 と非常に小さい能率の境界を確かめる"},
    #  "処理":["面積 0 は作業時間 0 になることを確かめる","能率が小さい正の値でも有限の時間になることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_work_hours_boundary(self):
        # 面積 0 は作業なしなので 0 時間
        self.assertEqual(fuel_tools.work_hours(0, 2), 0.0)
        # 能率が小さい正の値でも ValueError にならず、時間は 面積 ÷ 能率 になる
        self.assertAlmostEqual(fuel_tools.work_hours(1, 0.001), 1000.0)

    # {"責務":{"test_fuel_liters_hand_calculated":"手計算の燃料の量を確かめる"},
    #  "処理":["50 kW・2 時間・250 g/kWh・0.85 kg/L で約 29.41 L になることを確かめる","密度 1.0 で単位換算だけになることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_fuel_liters_hand_calculated(self):
        # 手計算: 50 × 2 × 250 = 25000 g、÷ 1000 = 25 kg、÷ 0.85 = 約 29.4117647 L
        self.assertAlmostEqual(fuel_tools.fuel_liters(50, 2, 250, 0.85), 25 / 0.85, places=9)
        # 手計算: 10 × 1 × 200 = 2000 g、÷ 1000 = 2 kg、密度 1.0 で 2 L
        self.assertAlmostEqual(fuel_tools.fuel_liters(10, 1, 200, 1.0), 2.0)

    # {"責務":{"test_fuel_liters_boundary":"出力・時間・消費率が 0 の境界を確かめる"},
    #  "処理":["出力 0 は燃料 0 になることを確かめる","時間 0 は燃料 0 になることを確かめる","消費率 0 は燃料 0 になることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_fuel_liters_boundary(self):
        # 出力 0 は燃料 0
        self.assertEqual(fuel_tools.fuel_liters(0, 5, 250, 0.85), 0.0)
        # 作業時間 0 は燃料 0
        self.assertEqual(fuel_tools.fuel_liters(50, 0, 250, 0.85), 0.0)
        # 消費率 0 は燃料 0
        self.assertEqual(fuel_tools.fuel_liters(100, 1, 0, 0.85), 0.0)

    # {"責務":{"test_fuel_for_area_hand_calculated":"面積と能率から燃料の量を求める流れを手計算の値で確かめる"},
    #  "処理":["10 ha・2.5 ha/時 で 4 時間、50 kW・250 g/kWh・0.85 kg/L で約 58.82 L になることを確かめる","面積 0 は燃料 0 になることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_fuel_for_area_hand_calculated(self):
        # 手計算: 作業時間 10 ÷ 2.5 = 4 h、燃料 50 × 4 × 250 = 50000 g = 50 kg、50 ÷ 0.85 = 約 58.8235294 L
        self.assertAlmostEqual(fuel_tools.fuel_for_area(10, 2.5, 50, 250, 0.85), 50 / 0.85, places=9)
        # 面積 0 は作業時間 0、燃料 0
        self.assertEqual(fuel_tools.fuel_for_area(0, 2, 50, 250, 0.85), 0.0)

    # {"責務":{"test_fuel_for_area_matches_parts":"fuel_for_area が work_hours と fuel_liters の組み合わせと一致することを確かめる"},
    #  "処理":["同じ入力で、分けて計算した値と一致することを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_fuel_for_area_matches_parts(self):
        hours = fuel_tools.work_hours(7.5, 1.25)
        expected = fuel_tools.fuel_liters(60, hours, 230, 0.83)
        self.assertAlmostEqual(fuel_tools.fuel_for_area(7.5, 1.25, 60, 230, 0.83), expected)

    # {"責務":{"test_work_hours_invalid":"能率が 0 以下・面積が負・数でない値を ValueError にすることを確かめる"},
    #  "処理":["能率 0 と負の値を拒否する","面積の負の値を拒否する","bool・文字列・None・inf・nan を拒否する"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_work_hours_invalid(self):
        # 能率 0 は時間が定まらないので拒否する
        with self.assertRaises(ValueError):
            fuel_tools.work_hours(10, 0)
        # 能率が負の値も拒否する
        with self.assertRaises(ValueError):
            fuel_tools.work_hours(10, -1)
        # 面積が負の値も拒否する
        with self.assertRaises(ValueError):
            fuel_tools.work_hours(-1, 2)
        # 数でない値・bool・有限でない値を拒否する
        for bad in (True, "10", None, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                fuel_tools.work_hours(bad, 2)
            with self.assertRaises(ValueError):
                fuel_tools.work_hours(10, bad)

    # {"責務":{"test_fuel_liters_invalid":"負の値・密度が 0 以下などを ValueError にすることを確かめる"},
    #  "処理":["密度 0 と負の値を拒否する","出力・時間・消費率の負の値を拒否する","数でない値を拒否する"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_fuel_liters_invalid(self):
        # 密度 0 は割る数なので拒否する
        with self.assertRaises(ValueError):
            fuel_tools.fuel_liters(50, 2, 250, 0)
        # 密度が負の値も拒否する
        with self.assertRaises(ValueError):
            fuel_tools.fuel_liters(50, 2, 250, -0.85)
        # 出力・時間・消費率の負の値を拒否する
        with self.assertRaises(ValueError):
            fuel_tools.fuel_liters(-1, 2, 250, 0.85)
        with self.assertRaises(ValueError):
            fuel_tools.fuel_liters(50, -2, 250, 0.85)
        with self.assertRaises(ValueError):
            fuel_tools.fuel_liters(50, 2, -250, 0.85)
        # 数でない値を拒否する
        with self.assertRaises(ValueError):
            fuel_tools.fuel_liters(50, 2, 250, "0.85")

    # {"責務":{"test_fuel_for_area_invalid":"fuel_for_area が不正入力を ValueError にすることを確かめる"},
    #  "処理":["能率 0 を拒否する","密度 0 を拒否する","負の出力を拒否する"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_fuel_for_area_invalid(self):
        # 能率 0 は作業時間が定まらないので拒否する
        with self.assertRaises(ValueError):
            fuel_tools.fuel_for_area(10, 0, 50, 250, 0.85)
        # 密度 0 は拒否する
        with self.assertRaises(ValueError):
            fuel_tools.fuel_for_area(10, 2.5, 50, 250, 0)
        # 負の出力は拒否する
        with self.assertRaises(ValueError):
            fuel_tools.fuel_for_area(10, 2.5, -50, 250, 0.85)


if __name__ == "__main__":
    unittest.main()
