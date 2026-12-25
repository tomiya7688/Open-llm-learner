"""shift_weights モジュールの単体試験。

実行は core/cmd/mods/train で `python3 -m unittest test_shift_weights -q` とする。
"""

import unittest

from shift_weights import (
    bit_state_step,
    count_ops,
    from_shift,
    run_states,
    shift_matvec,
    to_shift,
)


# {"責務":"to_shift・from_shift・演算の振る舞いを試験する","処理":["既知の値の近似結果を確かめる","往復変換と不正入力の拒否を確かめる","行列積・ビット並列遷移・演算数を確かめる"],"引数":{},"戻り値":"なし（unittest の結果で判定する）","エラー":"期待と違う時は unittest の失敗になる"}
class ShiftWeightsTest(unittest.TestCase):
    # 既知の値の近似（1.0 は 2**0）
    def test_to_shift_one(self):
        self.assertEqual(to_shift(1.0), {"sign": 1, "exp": 0, "zero": False})

    # 0.5 は 2**-1
    def test_to_shift_half(self):
        self.assertEqual(to_shift(0.5), {"sign": 1, "exp": -1, "zero": False})

    # 3.0 は log2(3)≈1.58 を丸めて指数2（近似値は4.0）
    def test_to_shift_three_rounds_to_four(self):
        self.assertEqual(to_shift(3.0), {"sign": 1, "exp": 2, "zero": False})

    # 負の値は符号 -1 で表す
    def test_to_shift_negative(self):
        self.assertEqual(to_shift(-4.0), {"sign": -1, "exp": 2, "zero": False})

    # 0 は零フラグ付きで表す
    def test_to_shift_zero(self):
        self.assertEqual(to_shift(0.0), {"sign": 0, "exp": 0, "zero": True})

    # 2のべき乗は from_shift で元の値に戻る
    def test_round_trip_powers_of_two(self):
        for k in range(-5, 6):
            value = 2.0 ** k
            self.assertEqual(from_shift(to_shift(value)), value)

    # 零は 0.0 に戻る
    def test_from_shift_zero(self):
        self.assertEqual(from_shift(to_shift(0.0)), 0.0)

    # bool は重みとして拒否する
    def test_to_shift_rejects_bool(self):
        with self.assertRaises(ValueError):
            to_shift(True)

    # NaN と無限大は拒否する
    def test_to_shift_rejects_nan_and_inf(self):
        with self.assertRaises(ValueError):
            to_shift(float("nan"))
        with self.assertRaises(ValueError):
            to_shift(float("inf"))

    # 文字列などの非数は TypeError
    def test_to_shift_rejects_non_number(self):
        with self.assertRaises(TypeError):
            to_shift("1.0")

    # キーが不足・余分な表現は拒否する
    def test_from_shift_rejects_bad_key(self):
        with self.assertRaises(ValueError):
            from_shift({"sign": 1, "exp": 0})
        with self.assertRaises(ValueError):
            from_shift({"sign": 1, "exp": 0, "zero": False, "extra": 1})

    # 符号が -1・0・1 以外、または bool の符号は拒否する
    def test_from_shift_rejects_bad_sign(self):
        with self.assertRaises(ValueError):
            from_shift({"sign": 2, "exp": 0, "zero": False})
        with self.assertRaises(ValueError):
            from_shift({"sign": True, "exp": 0, "zero": False})

    # 2x2 の行列積を手計算と照合する
    # 行0: 1.0*3 + 2.0*4 = 11、行1: -0.5*3 + 0.0*4 = -1.5
    def test_shift_matvec_two_by_two(self):
        w = [
            [to_shift(1.0), to_shift(2.0)],
            [to_shift(-0.5), to_shift(0.0)],
        ]
        self.assertEqual(shift_matvec(w, [3.0, 4.0]), [11.0, -1.5])

    # 行の長さが x と違う時は ValueError
    def test_shift_matvec_length_mismatch(self):
        w = [[to_shift(1.0), to_shift(1.0)]]
        with self.assertRaises(ValueError):
            shift_matvec(w, [1.0])

    # 小さな遷移表での1ステップ（ビットごとに遷移し OR で合成する）
    def test_bit_state_step_small_table(self):
        # 状態ビットと入力ビットの組に対する次の状態（1ビット値）
        table = {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0}
        # 0b10 と 0b11 の XOR 相当: b0=(0,1)->1, b1=(1,1)->0
        self.assertEqual(bit_state_step(0b10, 0b11, table), 0b01)

    # 遷移表に必要なキーがない時は ValueError
    def test_bit_state_step_missing_key(self):
        table = {(0, 0): 0, (0, 1): 1, (1, 0): 1}
        with self.assertRaises(ValueError):
            bit_state_step(0b1, 0b1, table)

    # bool と負の値は拒否する
    def test_bit_state_step_rejects_bool_and_negative(self):
        table = {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0}
        with self.assertRaises(ValueError):
            bit_state_step(True, 1, table)
        with self.assertRaises(ValueError):
            bit_state_step(-1, 1, table)

    # 入力列を順に適用した結果が1ステップずつの結果と一致する
    def test_run_states_matches_sequential_steps(self):
        table = {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0}
        inputs = [0b1, 0b1, 0b0]
        expected = 0
        for x in inputs:
            expected = bit_state_step(expected, x, table)
        self.assertEqual(run_states(0, inputs, table), expected)

    # 入力列が空なら ValueError
    def test_run_states_empty_list(self):
        table = {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0}
        with self.assertRaises(ValueError):
            run_states(0, [], table)

    # 演算数は乗算0回、シフト加算は行数×列数
    def test_count_ops_values(self):
        self.assertEqual(count_ops(3, 4), {"multiply": 0, "shift_add": 12})
        self.assertEqual(count_ops(0, 5), {"multiply": 0, "shift_add": 0})

    # 負の値と bool は ValueError
    def test_count_ops_errors(self):
        with self.assertRaises(ValueError):
            count_ops(-1, 2)
        with self.assertRaises(ValueError):
            count_ops(2, True)


if __name__ == "__main__":
    unittest.main()
