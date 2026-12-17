# handout_copies（U5316）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"配布部数の計算、切り上げ、範囲外の拒否、結果の表示を試験する"}}
import unittest

from handout_copies import handout_copies


class HandoutCopiesTest(unittest.TestCase):
    # {"責務":{"HandoutCopiesTest":"handout_copies の計算結果と拒否する入力を試験する"}}

    # 試験名: 代表的な値で予備を含めて切り上げる
    def test_typical_values_round_up(self):
        # 25人×2部×1.10 = 55 部（ちょうど）
        self.assertEqual(handout_copies(25, 2, 10)["部数"], 55)
        # 7人×3部×1.15 = 24.15 → 切り上げて 25 部
        self.assertEqual(handout_copies(7, 3, 15)["部数"], 25)
        # 予備 0% なら人数×部数そのまま
        self.assertEqual(handout_copies(4, 5, 0)["部数"], 20)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            handout_copies(0, 1, 0)       # 人数は 1 以上
        with self.assertRaises(ValueError):
            handout_copies(-3, 1, 0)      # 負の人数
        with self.assertRaises(ValueError):
            handout_copies(3, 0, 0)       # 部数は 1 以上
        with self.assertRaises(ValueError):
            handout_copies(3, 1, 51)      # 予備は 50 まで
        with self.assertRaises(ValueError):
            handout_copies(3, 1, -1)      # 予備は負にできない
        with self.assertRaises(ValueError):
            handout_copies(2.5, 1, 0)     # 整数でない
        with self.assertRaises(ValueError):
            handout_copies(True, 1, 0)    # 真偽値は拒否

    # 試験名: 結果は整数の部数と「部」の表示
    def test_result_type_and_display(self):
        result = handout_copies(10, 1, 0)
        self.assertIsInstance(result["部数"], int)
        self.assertEqual(result, {"部数": 10, "表示": "10 部"})


if __name__ == "__main__":
    unittest.main()
