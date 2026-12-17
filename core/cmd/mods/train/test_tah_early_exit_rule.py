# tah_early_exit_rule の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"早期終了の判定、既定の無効、閾値の境界、不正な入力の拒否を試験する"}}
import unittest

from tah_early_exit_rule import decide_exit


class DecideExitTest(unittest.TestCase):
    # {"責務":{"DecideExitTest":"decide_exit の判定結果と拒否する入力を試験する"}}

    # 既定（無効）では止めず、省く層は 0
    def test_disabled_by_default(self):
        result = decide_exit([0.99, 0.99, 0.99], 0.5)
        self.assertEqual(result, {"exit_layer": None, "skipped_layers": 0, "reason": "無効（既定）"})

    # 有効の時、最初に閾値に達した層で止め、後ろの層を省く
    def test_stops_at_first_layer_over_threshold(self):
        result = decide_exit([0.1, 0.8, 0.95, 0.99], 0.8, enabled=True)
        self.assertEqual(result["exit_layer"], 1)
        self.assertEqual(result["skipped_layers"], 2)

    # 閾値ちょうどの信頼度は「閾値以上」として止める（境界）
    def test_threshold_is_inclusive(self):
        result = decide_exit([0.5], 0.5, enabled=True)
        self.assertEqual(result["exit_layer"], 0)
        self.assertEqual(result["skipped_layers"], 0)

    # どの層も閾値に届かなければ止めない
    def test_never_stops_below_threshold(self):
        result = decide_exit([0.1, 0.2, 0.3], 0.9, enabled=True)
        self.assertIsNone(result["exit_layer"])
        self.assertEqual(result["skipped_layers"], 0)

    # 閾値が 1 の時、信頼度 1.0 の層だけで止める。0 は閾値に使えない（境界）
    def test_threshold_one_and_zero_bound(self):
        self.assertEqual(decide_exit([0.9, 1.0], 1, enabled=True)["exit_layer"], 1)
        with self.assertRaises(ValueError):
            decide_exit([0.5], 0, enabled=True)

    # 閾値が範囲外、信頼度が範囲外・NaN、空の列は拒否する
    def test_rejects_out_of_range_values(self):
        with self.assertRaises(ValueError):
            decide_exit([0.5], 1.5)
        with self.assertRaises(ValueError):
            decide_exit([1.2], 0.5)
        with self.assertRaises(ValueError):
            decide_exit([float("nan")], 0.5)
        with self.assertRaises(ValueError):
            decide_exit([], 0.5)

    # 型が違う入力は TypeError にする
    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            decide_exit("0.5", 0.5)
        with self.assertRaises(TypeError):
            decide_exit([0.5], "0.5")
        with self.assertRaises(TypeError):
            decide_exit([True], 0.5)
        with self.assertRaises(TypeError):
            decide_exit([0.5], 0.5, enabled=1)


if __name__ == "__main__":
    unittest.main()
