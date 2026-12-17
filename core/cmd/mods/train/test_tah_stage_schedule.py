# tah_stage_schedule の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"段階ごとの文書数の割り振り、合計、累計、入力の検査を試験する"}}
import unittest

from tah_stage_schedule import stage_sizes


class StageSizesTest(unittest.TestCase):
    # {"責務":{"StageSizesTest":"stage_sizes の割り振りと拒否する入力を試験する"}}

    # 試験名: 割り切れる時は全段階が同じ件数になる
    def test_even_split(self):
        result = stage_sizes(12, 3)
        self.assertEqual(result["sizes"], [4, 4, 4])
        self.assertEqual(result["cumulative"], [4, 8, 12])

    # 試験名: 余りは前の段階から 1 件ずつ足され、合計は厳密に num_docs になる
    def test_remainder_goes_to_earlier_stages(self):
        result = stage_sizes(10, 4)
        self.assertEqual(result["sizes"], [3, 3, 2, 2])
        self.assertEqual(sum(result["sizes"]), 10)
        self.assertEqual(result["cumulative"][-1], 10)

    # 試験名: 段階が 1 つなら全件が 1 段階に入る（境界）
    def test_single_stage(self):
        result = stage_sizes(7, 1)
        self.assertEqual(result, {"sizes": [7], "cumulative": [7]})

    # 試験名: 段階数と文書数が同じなら、全段階が 1 件ずつになる（境界）
    def test_stages_equal_docs(self):
        result = stage_sizes(5, 5)
        self.assertEqual(result["sizes"], [1, 1, 1, 1, 1])
        self.assertEqual(result["cumulative"], [1, 2, 3, 4, 5])

    # 試験名: 0 以下の値は ValueError、段階が文書数を超える時も ValueError
    def test_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            stage_sizes(0, 1)
        with self.assertRaises(ValueError):
            stage_sizes(5, 0)
        with self.assertRaises(ValueError):
            stage_sizes(3, 4)

    # 試験名: 整数でない値（bool・小数を含む）は TypeError
    def test_non_int_rejected(self):
        with self.assertRaises(TypeError):
            stage_sizes(10.0, 2)
        with self.assertRaises(TypeError):
            stage_sizes(10, True)


if __name__ == "__main__":
    unittest.main()
