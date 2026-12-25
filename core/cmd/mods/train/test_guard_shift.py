"""guard_shift（警備の交代の時刻の計算）の試験。

標準ライブラリの unittest だけで、正しい例、境界の例、不正な入力の例を確かめる。
"""

import unittest

from guard_shift import find_overlaps, shift_lengths


class ShiftLengthsTest(unittest.TestCase):
    # 勤務の長さの計算を確かめる試験。

    def test_normal_shift_length(self):
        # 日をまたがない勤務は、終了から開始を引いた分数になる。
        shifts = [{"name": "日勤", "start": 540, "end": 1020}]
        self.assertEqual(shift_lengths(shifts), [{"name": "日勤", "minutes": 480}])

    def test_midnight_crossing_length(self):
        # 22:00 から 06:00 までは 480 分になる。
        shifts = [{"name": "夜勤", "start": 1320, "end": 360}]
        self.assertEqual(shift_lengths(shifts), [{"name": "夜勤", "minutes": 480}])

    def test_lengths_keep_input_order(self):
        # 複数の勤務は入力と同じ順に並ぶ。
        shifts = [
            {"name": "夜勤", "start": 1320, "end": 360},
            {"name": "日勤", "start": 0, "end": 60},
        ]
        result = shift_lengths(shifts)
        self.assertEqual([item["name"] for item in result], ["夜勤", "日勤"])
        self.assertEqual([item["minutes"] for item in result], [480, 60])


class FindOverlapsTest(unittest.TestCase):
    # 勤務の重なりの計算を確かめる試験。

    def test_overlap_found_with_minutes(self):
        # 16:00 から 17:00 までの 60 分が重なる。
        shifts = [
            {"name": "A", "start": 540, "end": 1020},
            {"name": "B", "start": 960, "end": 1200},
        ]
        self.assertEqual(find_overlaps(shifts), [{"a": "A", "b": "B", "minutes": 60}])

    def test_no_overlap(self):
        # 時間が重ならない勤務の組は返さない。
        shifts = [
            {"name": "A", "start": 540, "end": 600},
            {"name": "B", "start": 660, "end": 720},
        ]
        self.assertEqual(find_overlaps(shifts), [])

    def test_touching_end_and_start_is_not_overlap(self):
        # 終わりと始まりが同じ時刻なら、重なりとしない。
        shifts = [
            {"name": "A", "start": 540, "end": 600},
            {"name": "B", "start": 600, "end": 660},
        ]
        self.assertEqual(find_overlaps(shifts), [])

    def test_overlap_across_midnight(self):
        # 夜勤（22:00〜06:00）と 05:00〜07:00 は、05:00〜06:00 の 60 分が重なる。
        shifts = [
            {"name": "夜勤", "start": 1320, "end": 360},
            {"name": "早朝", "start": 300, "end": 420},
        ]
        self.assertEqual(find_overlaps(shifts), [{"a": "夜勤", "b": "早朝", "minutes": 60}])

    def test_two_midnight_shifts_overlap_on_both_sides(self):
        # 日をまたぐ2つの勤務は、深夜前の 60 分と深夜後の 120 分で 180 分が重なる。
        shifts = [
            {"name": "A", "start": 1320, "end": 360},
            {"name": "B", "start": 1380, "end": 120},
        ]
        self.assertEqual(find_overlaps(shifts), [{"a": "A", "b": "B", "minutes": 180}])


class ValidationTest(unittest.TestCase):
    # 不正な入力の扱いを確かめる試験。

    def test_bad_type_raises_type_error(self):
        # list でない入力、dict でない要素は TypeError になる。
        with self.assertRaises(TypeError):
            shift_lengths(({"name": "A", "start": 0, "end": 60},))
        with self.assertRaises(TypeError):
            find_overlaps([{"name": "A", "start": 0, "end": 60}, "夜勤"])

    def test_out_of_range_value_raises_value_error(self):
        # 0 から 1439 の外の値は ValueError になる。
        with self.assertRaises(ValueError):
            shift_lengths([{"name": "A", "start": 1440, "end": 60}])
        with self.assertRaises(ValueError):
            find_overlaps([{"name": "A", "start": 0, "end": -1}])

    def test_empty_list_raises_value_error(self):
        # 空の列は ValueError になる。
        with self.assertRaises(ValueError):
            shift_lengths([])
        with self.assertRaises(ValueError):
            find_overlaps([])

    def test_missing_key_bool_and_empty_name_raise_value_error(self):
        # キーの欠落、bool 値、空の名前は ValueError になる。
        with self.assertRaises(ValueError):
            shift_lengths([{"name": "A", "start": 0}])
        with self.assertRaises(ValueError):
            shift_lengths([{"name": "A", "start": True, "end": 60}])
        with self.assertRaises(ValueError):
            find_overlaps([{"name": "", "start": 0, "end": 60}])


if __name__ == "__main__":
    unittest.main()
