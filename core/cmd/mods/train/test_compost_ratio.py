# compost_ratio（U4819）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"堆肥の配合の計算、合計の一致、拒否する入力を試験する"}}
import unittest

from compost_ratio import compost_ratio


class CompostRatioTest(unittest.TestCase):
    # {"責務":{"CompostRatioTest":"compost_ratio の配合結果と拒否する入力を試験する"}}

    # 試験名: 各材料の重さを配合比の合計で割り、総量に掛ける
    def test_splits_total_by_ratio(self):
        # 配合比 2:1:1 で総量 1000 グラムなら、500・250・250 グラム
        result = compost_ratio(1000, {"落ち葉": 2, "米ぬか": 1, "鶏糞": 1})
        self.assertEqual(result, {"落ち葉": 500, "米ぬか": 250, "鶏糞": 250})

    # 試験名: 材料の合計は必ず総量と一致する（割り切れない時も）
    def test_materials_sum_to_total(self):
        # 10 グラムを三等分すると 3.33… になるが、合計は 10 に一致させる
        result = compost_ratio(10, {"落ち葉": 1, "米ぬか": 1, "鶏糞": 1})
        self.assertEqual(sum(result.values()), 10)
        self.assertEqual(result, {"落ち葉": 4, "米ぬか": 3, "鶏糞": 3})

    # 試験名: 総量が 0 なら全ての材料が 0 グラムになる
    def test_zero_total_gives_zero_each(self):
        self.assertEqual(compost_ratio(0, {"落ち葉": 1, "米ぬか": 1}), {"落ち葉": 0, "米ぬか": 0})

    # 試験名: 材料が空、配合比の合計が 0 は拒否する
    def test_rejects_empty_or_zero_ratio(self):
        with self.assertRaises(ValueError):
            compost_ratio(1000, {})
        with self.assertRaises(ValueError):
            compost_ratio(1000, {"落ち葉": 0, "米ぬか": 0})

    # 試験名: 負の配合比や小数の総量は拒否する
    def test_rejects_invalid_values(self):
        with self.assertRaises(ValueError):
            compost_ratio(1000, {"落ち葉": -1, "米ぬか": 2})
        with self.assertRaises(ValueError):
            compost_ratio(1000.5, {"落ち葉": 1})
        with self.assertRaises(ValueError):
            compost_ratio(-1, {"落ち葉": 1})
