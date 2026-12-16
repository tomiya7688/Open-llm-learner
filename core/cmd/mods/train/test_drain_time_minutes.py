# drain_time_minutes（U4811）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"排水にかかる分数の切り上げ、水量 0 の扱い、不正な入力の拒否を試験する"}}
import unittest

from drain_time_minutes import drain_time_minutes


class DrainTimeMinutesTest(unittest.TestCase):
    # {"責務":{"DrainTimeMinutesTest":"drain_time_minutes の計算結果と拒否する入力を試験する"}}

    # 試験名: 水量を流量で割り、端数を切り上げて分数を返す
    def test_rounds_up_partial_minutes(self):
        # 10 リットルを 3 リットル毎分で排水すると 3.33 分なので 4 分
        self.assertEqual(drain_time_minutes(10, 3), 4)
        # ちょうど割り切れる時は切り上げない
        self.assertEqual(drain_time_minutes(12, 3), 4)

    # 試験名: 水量 0 は 0 分を返す
    def test_zero_volume_returns_zero(self):
        self.assertEqual(drain_time_minutes(0, 5), 0)

    # 試験名: 流量が 0 以下、または水量が負なら ValueError
    def test_invalid_flow_or_volume_raises(self):
        with self.assertRaises(ValueError):
            drain_time_minutes(10, 0)
        with self.assertRaises(ValueError):
            drain_time_minutes(10, -1)
        with self.assertRaises(ValueError):
            drain_time_minutes(-1, 5)

    # 試験名: 数値でない値は ValueError
    def test_non_numeric_raises(self):
        with self.assertRaises(ValueError):
            drain_time_minutes("10", 5)
        with self.assertRaises(ValueError):
            drain_time_minutes(True, 5)


if __name__ == "__main__":
    unittest.main()
