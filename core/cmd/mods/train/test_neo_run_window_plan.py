# neo_run_window_plan の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_run_window_plan import run_windows


# {"責務":{"RunWindowsTest":"run_windows の分の換算、0 時またぎ、終日と、不正・空の入力を確かめる"},
#  "処理":["同じ日の枠が一日の分と長さに直ることを確かめる","0 時をまたぐ枠が crosses_midnight と長さになることを確かめる","開始と終了が同じ枠が終日になることを確かめる","不正な時・分・型と空の配列が正しく扱われることを確かめる"]}
class RunWindowsTest(unittest.TestCase):
    # 正常: 同じ日の枠は、一日の分に直り、長さは終了 − 開始
    def test_same_day_window(self):
        result = run_windows([(9, 30, 17, 0)])
        self.assertEqual(result, [
            {"start_min": 570, "end_min": 1020, "crosses_midnight": False, "minutes": 450},
        ])

    # 正常: 終了が開始より前の枠は 0 時をまたぎ、長さは 1440 を足した差
    def test_window_crossing_midnight(self):
        result = run_windows([(22, 0, 6, 0)])
        self.assertEqual(result, [
            {"start_min": 1320, "end_min": 360, "crosses_midnight": True, "minutes": 480},
        ])

    # 正常: 開始と終了が同じ枠は終日（0〜1439、1440 分、またがない）
    def test_same_start_and_end_is_whole_day(self):
        result = run_windows([(8, 15, 8, 15)])
        self.assertEqual(result, [
            {"start_min": 0, "end_min": 1439, "crosses_midnight": False, "minutes": 1440},
        ])

    # 正常: 枠の順は変えず、枠ごとに 1 件ずつ返す
    def test_keeps_order_of_windows(self):
        result = run_windows([(1, 0, 2, 0), (23, 0, 0, 30)])
        self.assertEqual([item["minutes"] for item in result], [60, 90])

    # 空: 枠が無ければ空の配列
    def test_empty_windows_give_empty_list(self):
        self.assertEqual(run_windows([]), [])

    # 不正: 時が 0〜23 の外、または分が 0〜59 の外なら ValueError
    def test_out_of_range_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            run_windows([(24, 0, 1, 0)])
        with self.assertRaises(ValueError):
            run_windows([(1, 60, 2, 0)])
        with self.assertRaises(ValueError):
            run_windows([(1, 0, -1, 0)])
        with self.assertRaises(ValueError):
            run_windows([(1, 0, 2)])

    # 不正: 枠が tuple でない、配列でない、または要素が整数でなければ TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            run_windows((1, 0, 2, 0))
        with self.assertRaises(TypeError):
            run_windows([[1, 0, 2, 0]])
        with self.assertRaises(TypeError):
            run_windows([(1.0, 0, 2, 0)])
        with self.assertRaises(TypeError):
            run_windows([(True, 0, 2, 0)])


if __name__ == "__main__":
    unittest.main()
