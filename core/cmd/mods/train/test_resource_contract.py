# resource_contract.check_resource_contract の試験（R01・17.1）。
# 外部への通信はせず、同じ入力で同じ結果になることを確かめる。
import unittest

from resource_contract import check_resource_contract


# {"責務":{"ResourceContractTest":"資源交換契約の検査の正常系・異常系を確かめる"},
#  "処理":["正常な値では空の一覧が返ることを確かめる","0 以下の時間・メモリ、範囲外の精度で説明文が返ることを確かめる","数値でない値・bool で TypeError が出ることを確かめる"],
#  "副作用":"なし",
#  "補足":"試験の件数は各テストメソッドの検査の数で数える"}
class ResourceContractTest(unittest.TestCase):
    # 規則を満たす値では問題が無いので、空の一覧になる
    def test_valid_values_return_empty_list(self):
        self.assertEqual(check_resource_contract(3600, 16, 8, 0.5), [])

    # 境界値の 0 と 1 は、精度では許される（時間・メモリは 0 が許されない）
    def test_accuracy_bounds_are_inclusive(self):
        self.assertEqual(check_resource_contract(1, 1, 1, 0), [])
        self.assertEqual(check_resource_contract(1, 1, 1, 1), [])

    # 整数と小数のどちらも数値として受け付ける
    def test_int_and_float_are_accepted(self):
        self.assertEqual(check_resource_contract(10, 2.5, 4, 1), [])

    # 時間が 0 の時は説明文が 1 件返る
    def test_zero_time_is_reported(self):
        problems = check_resource_contract(0, 16, 8, 0.5)
        self.assertEqual(len(problems), 1)
        self.assertIn("最大時間", problems[0])

    # 負の時間も説明文になる
    def test_negative_time_is_reported(self):
        problems = check_resource_contract(-1, 16, 8, 0.5)
        self.assertEqual(len(problems), 1)
        self.assertIn("最大時間", problems[0])

    # RAM が 0 の時は説明文が返る
    def test_zero_ram_is_reported(self):
        problems = check_resource_contract(3600, 0, 8, 0.5)
        self.assertEqual(len(problems), 1)
        self.assertIn("RAM", problems[0])

    # VRAM が 0 以下の時も説明文が返る
    def test_non_positive_vram_is_reported(self):
        problems = check_resource_contract(3600, 16, 0, 0.5)
        self.assertEqual(len(problems), 1)
        self.assertIn("VRAM", problems[0])
        problems = check_resource_contract(3600, 16, -2, 0.5)
        self.assertEqual(len(problems), 1)

    # 精度が 1 を超える、または負の時は説明文が返る
    def test_accuracy_out_of_range_is_reported(self):
        problems = check_resource_contract(3600, 16, 8, 1.01)
        self.assertEqual(len(problems), 1)
        self.assertIn("目標精度", problems[0])
        problems = check_resource_contract(3600, 16, 8, -0.1)
        self.assertEqual(len(problems), 1)

    # 複数の問題があれば、その数だけ説明文が並ぶ
    def test_multiple_problems_are_all_reported(self):
        problems = check_resource_contract(0, -1, 0, 2)
        self.assertEqual(len(problems), 4)

    # NaN は規則を満たさないので、時間と精度の両方で説明文になる
    def test_nan_is_reported_as_problem(self):
        nan = float("nan")
        problems = check_resource_contract(nan, 16, 8, nan)
        self.assertEqual(len(problems), 2)

    # 文字列は数値でないので TypeError になる
    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_resource_contract("3600", 16, 8, 0.5)

    # None は数値でないので TypeError になる
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_resource_contract(3600, None, 8, 0.5)

    # bool は数値として扱わないので TypeError になる
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_resource_contract(3600, 16, True, 0.5)
        with self.assertRaises(TypeError):
            check_resource_contract(3600, 16, 8, False)


if __name__ == "__main__":
    unittest.main()
