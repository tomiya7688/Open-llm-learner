"""issue139_scan の試験。選択的スキャン、デルタ則更新、参照比較の境界と異常系を確かめる。"""

import unittest

from issue139_scan import delta_update, scan_reference_equal, selective_scan


# {"責務":"issue139_scan の純粋関数に対する単体試験をまとめる","処理":["選択的スキャンの正常系と異常系を試す","デルタ則更新の正常系と異常系を試す","参照比較の正常系と異常系を試す"],"引数":{},"戻り値":"なし","エラー":"なし"}
class Issue139ScanTest(unittest.TestCase):

    # {"責務":"既知の値で選択的スキャンの再帰を確かめる","処理":["小さな系列で h_t を手計算した値と比べる"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_selective_scan_matches_hand_computed_values(self):
        result = selective_scan([1, 2, 3], [0.5, 0.5, 0.5], [1, 1, 1])
        self.assertTrue(scan_reference_equal(result, [1.0, 2.5, 4.25]))

    # {"責務":"空の系列で空の結果が返ることを確かめる","処理":["空リストを入力して空リストを得る"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_selective_scan_empty_input_returns_empty(self):
        self.assertEqual(selective_scan([], [], []), [])

    # {"責務":"減衰係数 0 で過去の状態が消えることを確かめる","処理":["a_t = 0 の時点で h_t が b_t * x_t だけになることを見る"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_zero_decay_resets_state(self):
        result = selective_scan([5, 1], [1, 0], [1, 1])
        self.assertTrue(scan_reference_equal(result, [5.0, 1.0]))

    # {"責務":"減衰係数 1 で過去の状態がそのまま残ることを確かめる","処理":["a_t = 1 の時に累積和になることを見る"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_unit_decay_accumulates(self):
        result = selective_scan([1, 1, 1], [1, 1, 1], [1, 1, 1])
        self.assertTrue(scan_reference_equal(result, [1.0, 2.0, 3.0]))

    # {"責務":"長さ不一致を拒否することを確かめる","処理":["decays を短くして ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_selective_scan_rejects_length_mismatch(self):
        with self.assertRaises(ValueError):
            selective_scan([1, 2], [0.5], [1, 1])

    # {"責務":"範囲外の減衰係数（1 より大きい）を拒否することを確かめる","処理":["decays に 1.5 を入れて ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_selective_scan_rejects_decay_above_one(self):
        with self.assertRaises(ValueError):
            selective_scan([1], [1.5], [1])

    # {"責務":"負の減衰係数を拒否することを確かめる","処理":["decays に -0.1 を入れて ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_selective_scan_rejects_negative_decay(self):
        with self.assertRaises(ValueError):
            selective_scan([1], [-0.1], [1])

    # {"責務":"bool を数値として拒否することを確かめる","処理":["xs に True を入れて ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_selective_scan_rejects_bool(self):
        with self.assertRaises(ValueError):
            selective_scan([True], [0.5], [1])

    # {"責務":"NaN を拒否することを確かめる","処理":["inputs に NaN を入れて ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_selective_scan_rejects_nan(self):
        with self.assertRaises(ValueError):
            selective_scan([1.0], [0.5], [float("nan")])

    # {"責務":"無限大を拒否することを確かめる","処理":["xs に無限大を入れて ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_selective_scan_rejects_infinity(self):
        with self.assertRaises(ValueError):
            selective_scan([float("inf")], [0.5], [1.0])

    # {"責務":"リスト以外の入力を拒否することを確かめる","処理":["xs に整数を渡して ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_selective_scan_rejects_non_list(self):
        with self.assertRaises(ValueError):
            selective_scan(3, [0.5], [1.0])

    # {"責務":"beta が 0 の時に状態が変わらないことを確かめる","処理":["beta = 0 で入力状態と同じ値が返ることを見る"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_delta_update_beta_zero_keeps_state(self):
        result = delta_update([0.5, -1.0], [1.0, 1.0], [9.0, 9.0], 0.0)
        self.assertTrue(scan_reference_equal(result, [0.5, -1.0]))

    # {"責務":"one-hot の鍵と beta = 1 で目標値をそのまま書き込むことを確かめる","処理":["鍵の位置だけが目標値に一致することを見る"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_delta_update_one_hot_writes_target(self):
        result = delta_update([0.0, 0.0], [1.0, 0.0], [7.0, 0.0], 1.0)
        self.assertTrue(scan_reference_equal(result, [7.0, 0.0]))

    # {"責務":"部分的な更新量を手計算と比べることを確かめる","処理":["beta = 0.5 の場合の S_0 の値を確かめる","鍵が 0 の要素が変わらないことを確かめる"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_delta_update_partial_step(self):
        result = delta_update([0.0, 0.0], [1.0, 0.0], [2.0, 3.0], 0.5)
        self.assertTrue(scan_reference_equal(result, [1.0, 0.0]))

    # {"責務":"状態と鍵の長さ不一致を拒否することを確かめる","処理":["key を短くして ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_delta_update_rejects_length_mismatch(self):
        with self.assertRaises(ValueError):
            delta_update([0.0, 0.0], [1.0], [1.0, 1.0], 0.5)

    # {"責務":"beta が 1 を超える場合を拒否することを確かめる","処理":["beta = 1.2 で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_delta_update_rejects_beta_above_one(self):
        with self.assertRaises(ValueError):
            delta_update([0.0], [1.0], [1.0], 1.2)

    # {"責務":"beta に bool を渡した場合を拒否することを確かめる","処理":["beta = True で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_delta_update_rejects_bool_beta(self):
        with self.assertRaises(ValueError):
            delta_update([0.0], [1.0], [1.0], True)

    # {"責務":"状態に非有限値が含まれる場合を拒否することを確かめる","処理":["state に NaN を入れて ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_delta_update_rejects_non_finite_state(self):
        with self.assertRaises(ValueError):
            delta_update([float("nan")], [1.0], [1.0], 0.5)

    # {"責務":"許容誤差内の二つの列を等しいと判定することを確かめる","処理":["小さな差を含む列で True を得る"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_reference_equal_within_tolerance(self):
        self.assertTrue(scan_reference_equal([1.0, 2.0], [1.0 + 1e-12, 2.0]))

    # {"責務":"許容誤差を超える差を不一致と判定することを確かめる","処理":["差が tol を超える場合に False を得る"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_reference_equal_outside_tolerance(self):
        self.assertFalse(scan_reference_equal([1.0, 2.0], [1.0, 2.1]))

    # {"責務":"長さの違う列の比較を拒否することを確かめる","処理":["長さが異なる列で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_reference_equal_rejects_length_mismatch(self):
        with self.assertRaises(ValueError):
            scan_reference_equal([1.0], [1.0, 2.0])

    # {"責務":"負の許容誤差を拒否することを確かめる","処理":["tol = -1 で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_reference_equal_rejects_negative_tol(self):
        with self.assertRaises(ValueError):
            scan_reference_equal([1.0], [1.0], tol=-1.0)

    # {"責務":"選択的スキャンが手書きの参照ループと一致することを確かめる","処理":["乱数を使わない固定系列で参照ループと比べる"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_selective_scan_agrees_with_reference_loop(self):
        xs = [0.1 * i for i in range(10)]
        decays = [0.9 - 0.05 * i for i in range(10)]
        inputs = [1.0 - 0.1 * i for i in range(10)]
        expected = []
        h = 0.0
        for x, a, b in zip(xs, decays, inputs):
            h = a * h + b * x
            expected.append(h)
        self.assertTrue(scan_reference_equal(selective_scan(xs, decays, inputs), expected))


if __name__ == "__main__":
    unittest.main()
