# plan_shared_layers の正常系・循環・境界・エラー系を検証する unittest。
# 外部依存は使わず、標準ライブラリの unittest だけで実行する。

import unittest

from shared_layer_plan import plan_shared_layers


# {
#   "責務": { "PlanSharedLayersTest": "plan_shared_layers の戻り値と入力エラーを確かめる" },
#   "処理": ["正常系の割り付けを確認する", "循環の規則を確認する", "境界値を確認する", "不正入力で ValueError になることを確認する"],
#   "フィールド": {},
#   "補足": ["試験は副作用を持たず、入力ごとに独立して実行される"]
# }
class PlanSharedLayersTest(unittest.TestCase):
    # 正常系: 例として示された 6 層 2 ブロックの割り付けを確かめる
    def test_example_six_layers_two_blocks(self):
        # 期待値は仕様の例 [0, 1, 0, 1, 0, 1] と一致する必要がある
        self.assertEqual(plan_shared_layers(6, 2), [0, 1, 0, 1, 0, 1])

    # 正常系: 戻り値は list[int] で、長さが n_layer と一致する
    def test_result_is_list_of_length_n_layer(self):
        result = plan_shared_layers(5, 3)
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 5)
        self.assertTrue(all(isinstance(v, int) for v in result))

    # 循環: 共有ブロック番号が 0 から n_unique-1 の範囲に収まり、先頭から順に巡回する
    def test_cycles_in_order_over_blocks(self):
        self.assertEqual(plan_shared_layers(7, 3), [0, 1, 2, 0, 1, 2, 0])
        self.assertEqual(plan_shared_layers(4, 1), [0, 0, 0, 0])

    # 境界: n_unique == n_layer のときは各層が専用のブロックを持つ
    def test_boundary_n_unique_equals_n_layer(self):
        self.assertEqual(plan_shared_layers(4, 4), [0, 1, 2, 3])
        self.assertEqual(plan_shared_layers(1, 1), [0])

    # 境界: n_unique が 1 のときは全層が同じブロック 0 を使う
    def test_boundary_single_shared_block(self):
        self.assertEqual(plan_shared_layers(3, 1), [0, 0, 0])

    # エラー系: 型が int でない値は ValueError になる
    def test_non_int_raises(self):
        with self.assertRaises(ValueError):
            plan_shared_layers(4.0, 2)
        with self.assertRaises(ValueError):
            plan_shared_layers(4, "2")
        with self.assertRaises(ValueError):
            plan_shared_layers(None, 1)

    # エラー系: bool は int として扱わず ValueError になる
    def test_bool_raises(self):
        with self.assertRaises(ValueError):
            plan_shared_layers(True, 1)
        with self.assertRaises(ValueError):
            plan_shared_layers(2, False)

    # エラー系: 1 未満の値は ValueError になる
    def test_less_than_one_raises(self):
        with self.assertRaises(ValueError):
            plan_shared_layers(0, 1)
        with self.assertRaises(ValueError):
            plan_shared_layers(3, 0)
        with self.assertRaises(ValueError):
            plan_shared_layers(-1, -1)

    # エラー系: n_unique が n_layer を超えると ValueError になる
    def test_n_unique_greater_than_n_layer_raises(self):
        with self.assertRaises(ValueError):
            plan_shared_layers(2, 3)


if __name__ == "__main__":
    unittest.main()
