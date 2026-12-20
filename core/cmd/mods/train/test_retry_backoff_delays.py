"""build_backoff_delays の単体試験。"""

import unittest

from retry_backoff_delays import build_backoff_delays


# {"責務": "build_backoff_delays の正常系・境界・例外を検査する", "処理": "unittest の各テストメソッドで、戻り値と例外の種類を確かめる", "引数": "なし（unittest ランナーが実行する）", "戻り値": "なし", "エラー": "期待と異なる結果は AssertionError として報告される", "補足": "外部状態を使わず、何度実行しても同じ結果になる"}
class BuildBackoffDelaysTest(unittest.TestCase):
    # 正常系: 倍々に延び、上限で頭打ちになる
    def test_doubles_and_caps(self):
        self.assertEqual(build_backoff_delays(6, 1.0, 10.0), [1.0, 2.0, 4.0, 8.0, 10.0])

    # 正常系: 上限に達しない場合は倍々のまま
    def test_no_cap_reached(self):
        self.assertEqual(build_backoff_delays(4, 0.5, 100.0), [0.5, 1.0, 2.0])

    # 境界: attempts が 1 のときは待ち時間が無い
    def test_single_attempt_returns_empty(self):
        self.assertEqual(build_backoff_delays(1, 2.0, 8.0), [])

    # 境界: attempts が 2 のときは 1 個だけ
    def test_two_attempts_returns_one_delay(self):
        self.assertEqual(build_backoff_delays(2, 3.0, 8.0), [3.0])

    # 境界: base と cap が等しいと全て同じ値になる
    def test_base_equal_cap(self):
        self.assertEqual(build_backoff_delays(4, 5.0, 5.0), [5.0, 5.0, 5.0])

    # 境界: 大きな attempts でも溢れず、上限で止まる
    def test_large_attempts_stay_capped_without_overflow(self):
        delays = build_backoff_delays(2000, 1.0, 60.0)
        self.assertEqual(len(delays), 1999)
        self.assertEqual(delays[-1], 60.0)
        self.assertTrue(all(d <= 60.0 for d in delays))

    # 正常系: 整数の base と cap も受け付け、戻り値は float になる
    def test_int_arguments_are_accepted(self):
        delays = build_backoff_delays(3, 2, 10)
        self.assertEqual(delays, [2.0, 4.0])
        self.assertTrue(all(isinstance(d, float) for d in delays))

    # エラー: attempts が 0 以下は ValueError
    def test_attempts_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            build_backoff_delays(0, 1.0, 2.0)

    # エラー: base_seconds が 0 以下は ValueError
    def test_non_positive_base_raises_value_error(self):
        with self.assertRaises(ValueError):
            build_backoff_delays(3, 0.0, 2.0)

    # エラー: cap_seconds が base_seconds より小さいと ValueError
    def test_cap_below_base_raises_value_error(self):
        with self.assertRaises(ValueError):
            build_backoff_delays(3, 2.0, 1.0)

    # エラー: 非有限の値（inf・nan）は ValueError
    def test_non_finite_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            build_backoff_delays(3, float("inf"), float("inf"))
        with self.assertRaises(ValueError):
            build_backoff_delays(3, float("nan"), 2.0)

    # エラー: attempts の型違い（float・bool）は TypeError
    def test_attempts_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            build_backoff_delays(2.0, 1.0, 2.0)
        with self.assertRaises(TypeError):
            build_backoff_delays(True, 1.0, 2.0)

    # エラー: base_seconds・cap_seconds の型違い（文字列・bool）は TypeError
    def test_seconds_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            build_backoff_delays(3, "1.0", 2.0)
        with self.assertRaises(TypeError):
            build_backoff_delays(3, 1.0, False)


if __name__ == "__main__":
    unittest.main()
