# budget_alloc（Issue #153）の試験。配分の合計、下限、最大剰余法の例、割合の丸め、付け替えの合計と向きを確かめる。
# {"責務":{"モジュール":"budget_alloc の三つの関数を、正常系と誤りの両方で確かめる"},
#  "処理":["allocate の合計・下限・例を確かめる","allocate の誤りを ValueError にすることを確かめる","share_report の丸めと誤りを確かめる","reallocate の合計保存と移動の向きを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import budget_alloc  # noqa: E402


class AllocateTest(unittest.TestCase):
    # {"責務":{"test_sum_is_exact":"配分の合計が総数と常に一致することを確かめる"},"処理":["いくつかの総数と重みで配分し、合計を比べる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_sum_is_exact(self):
        for total in (0, 1, 7, 10, 99, 1000):
            for weights in ([1, 1, 1], [2, 1], [0.3, 0.7], [5, 0, 3]):
                parts = budget_alloc.allocate(total, weights)
                self.assertEqual(sum(parts), total)

    # {"責務":{"test_floor_respected":"各部分が下限以上になることを確かめる"},"処理":["下限を付けて配分し、全部の部分を比べる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_floor_respected(self):
        parts = budget_alloc.allocate(20, [1, 5, 0], floor=3)
        self.assertTrue(all(p >= 3 for p in parts))
        self.assertEqual(sum(parts), 20)

    # {"責務":{"test_floor_exact_total":"総数が下限の合計ちょうどなら、全部が下限になることを確かめる"},"処理":["総数 = 下限×個数で配分する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_floor_exact_total(self):
        self.assertEqual(budget_alloc.allocate(6, [1, 9, 4], floor=2), [2, 2, 2])

    # {"責務":{"test_total_below_floor_error":"総数が下限の合計より少ない時に ValueError になることを確かめる"},"処理":["総数 5 に対し下限 2×3 で配分し、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_total_below_floor_error(self):
        with self.assertRaises(ValueError):
            budget_alloc.allocate(5, [1, 1, 1], floor=2)

    # {"責務":{"test_all_zero_weights_error":"重みが全部 0 の時に ValueError になることを確かめる"},"処理":["全部 0 の重みで配分し、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_all_zero_weights_error(self):
        with self.assertRaises(ValueError):
            budget_alloc.allocate(10, [0, 0, 0])

    # {"責務":{"test_empty_weights_error":"重みが空の時に ValueError になることを確かめる"},"処理":["空の重みで配分し、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_empty_weights_error(self):
        with self.assertRaises(ValueError):
            budget_alloc.allocate(10, [])

    # {"責務":{"test_negative_weight_error":"負の重みが ValueError になることを確かめる"},"処理":["負の重みを含めて配分し、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_negative_weight_error(self):
        with self.assertRaises(ValueError):
            budget_alloc.allocate(10, [1, -1])

    # {"責務":{"test_bool_rejected":"bool の重み・総数・下限が ValueError になることを確かめる"},"処理":["True を各引数に入れ、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_bool_rejected(self):
        with self.assertRaises(ValueError):
            budget_alloc.allocate(10, [True, 1])
        with self.assertRaises(ValueError):
            budget_alloc.allocate(True, [1, 1])
        with self.assertRaises(ValueError):
            budget_alloc.allocate(10, [1, 1], floor=True)

    # {"責務":{"test_bad_type_error":"型の誤り（文字列の総数、非列の重み）が ValueError になることを確かめる"},"処理":["文字列の総数と数の重みで配分し、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_bad_type_error(self):
        with self.assertRaises(ValueError):
            budget_alloc.allocate("10", [1, 1])
        with self.assertRaises(ValueError):
            budget_alloc.allocate(10, 5)

    # {"責務":{"test_largest_remainder_example":"最大剰余法の既知の例（10 を 3 等分、7 を 2:1）が期待どおりになることを確かめる"},"処理":["10 を [1,1,1] で配分し [4,3,3] を確かめる","7 を [2,1] で配分し [5,2] を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_largest_remainder_example(self):
        self.assertEqual(budget_alloc.allocate(10, [1, 1, 1]), [4, 3, 3])
        self.assertEqual(budget_alloc.allocate(7, [2, 1]), [5, 2])

    # {"責務":{"test_zero_weight_gets_floor_only":"重みが 0 の部分は下限だけになることを確かめる"},"処理":["重み 0 を含めて配分し、その部分の値を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_zero_weight_gets_floor_only(self):
        self.assertEqual(budget_alloc.allocate(5, [0, 3], floor=1), [1, 4])

    # {"責務":{"test_zero_total":"総数 0 の時は全部 0 になることを確かめる"},"処理":["総数 0 で配分する"],"引数":{},"戻り値":{},"副作用":{}}
    def test_zero_total(self):
        self.assertEqual(budget_alloc.allocate(0, [1, 2]), [0, 0])

    # {"責務":{"test_float_weights_exact":"小数の重みでも浮動小数の誤差で合計がずれないことを確かめる"},"処理":["0.1 を 3 つ含む重みで配分し、合計と並びを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_float_weights_exact(self):
        parts = budget_alloc.allocate(10, [0.1, 0.1, 0.1])
        self.assertEqual(sum(parts), 10)
        self.assertEqual(parts, [4, 3, 3])


class ShareReportTest(unittest.TestCase):
    # {"責務":{"test_share_basic":"割合が部分を合計で割った値になることを確かめる"},"処理":["[1,2,1] の割合を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_share_basic(self):
        self.assertEqual(budget_alloc.share_report([1, 2, 1]), [0.25, 0.5, 0.25])

    # {"責務":{"test_share_rounding":"割合が小数第4位に丸められることを確かめる"},"処理":["1/3 の割合が 0.3333 になることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_share_rounding(self):
        self.assertEqual(budget_alloc.share_report([1, 1, 1]), [0.3333, 0.3333, 0.3333])

    # {"責務":{"test_share_empty_error":"空の配分で ValueError になることを確かめる"},"処理":["空の列で割合を出し、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_share_empty_error(self):
        with self.assertRaises(ValueError):
            budget_alloc.share_report([])

    # {"責務":{"test_share_zero_sum_error":"合計が 0 の時に ValueError になることを確かめる"},"処理":["全部 0 の配分で割合を出し、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_share_zero_sum_error(self):
        with self.assertRaises(ValueError):
            budget_alloc.share_report([0, 0])


class ReallocateTest(unittest.TestCase):
    # {"責務":{"test_reallocate_sum_preserved":"付け替えの前後で合計が変わらないことを確かめる"},"処理":["いくつかの移動数で付け替え、合計を比べる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_reallocate_sum_preserved(self):
        parts = [5, 3, 2]
        gains = [0.1, 0.5, 0.3]
        for shift in range(0, sum(parts) + 1):
            self.assertEqual(sum(budget_alloc.reallocate(parts, gains, shift)), sum(parts))

    # {"責務":{"test_reallocate_direction":"低い利得の部分から高い利得の部分へ移ることを確かめる"},"処理":["[5,3,2] の付け替え結果を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_reallocate_direction(self):
        self.assertEqual(budget_alloc.reallocate([5, 3, 2], [0.1, 0.5, 0.3], 2), [3, 5, 2])

    # {"責務":{"test_reallocate_zero_shift":"移動数 0 なら元の配分と同じになることを確かめる"},"処理":["移動数 0 で付け替える"],"引数":{},"戻り値":{},"副作用":{}}
    def test_reallocate_zero_shift(self):
        self.assertEqual(budget_alloc.reallocate([4, 4], [1, 2], 0), [4, 4])

    # {"責務":{"test_reallocate_does_not_mutate_input":"引数の配分が書き換えられないことを確かめる"},"処理":["元の list を付け替えた後も同じ値のままか確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_reallocate_does_not_mutate_input(self):
        parts = [3, 3]
        budget_alloc.reallocate(parts, [0, 1], 2)
        self.assertEqual(parts, [3, 3])

    # {"責務":{"test_reallocate_gains_length_error":"利得の長さが違う時に ValueError になることを確かめる"},"処理":["長さの違う利得で付け替え、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_reallocate_gains_length_error(self):
        with self.assertRaises(ValueError):
            budget_alloc.reallocate([1, 2], [1], 1)

    # {"責務":{"test_reallocate_shift_too_large_error":"移動数が合計を超える時に ValueError になることを確かめる"},"処理":["合計 3 に対し移動数 4 で付け替え、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_reallocate_shift_too_large_error(self):
        with self.assertRaises(ValueError):
            budget_alloc.reallocate([1, 2], [0, 1], 4)

    # {"責務":{"test_reallocate_negative_shift_error":"負の移動数が ValueError になることを確かめる"},"処理":["移動数 -1 で付け替え、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_reallocate_negative_shift_error(self):
        with self.assertRaises(ValueError):
            budget_alloc.reallocate([1, 2], [0, 1], -1)

    # {"責務":{"test_reallocate_single_part_error":"部分が 1 つだけで移動する時に ValueError になることを確かめる"},"処理":["1 つの部分で移動数 1 を指定し、例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_reallocate_single_part_error(self):
        with self.assertRaises(ValueError):
            budget_alloc.reallocate([3], [1], 1)

    # {"責務":{"test_reallocate_equal_gains_moves_by_index":"利得が同じ時は番号順に移ることを確かめる"},"処理":["利得が全部同じ配分で 1 歩移し、番号の小さい方から取り大きい方へ渡すことを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_reallocate_equal_gains_moves_by_index(self):
        self.assertEqual(budget_alloc.reallocate([2, 2, 2], [1, 1, 1], 1), [1, 3, 2])


if __name__ == "__main__":
    unittest.main()
