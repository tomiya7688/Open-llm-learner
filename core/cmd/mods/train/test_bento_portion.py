# bento_portion（U4715）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"弁当のご飯の量の表引きと拒否する入力を試験する"}}
import unittest

from bento_portion import bento_portion_grams


class BentoPortionGramsTest(unittest.TestCase):
    # {"責務":{"BentoPortionGramsTest":"bento_portion_grams の表引きと拒否する入力を試験する"}}

    # 年齢の区分と運動の量から、表の値をグラムで返す
    def test_looks_up_table_value(self):
        self.assertEqual(bento_portion_grams("成人", "ふつう"), 150)
        self.assertEqual(bento_portion_grams("中高生", "多い"), 220)

    # 同じ年齢の区分でも、運動の量によって値が変わる
    def test_activity_changes_portion(self):
        low = bento_portion_grams("成人", "少ない")
        high = bento_portion_grams("成人", "多い")
        self.assertLess(low, high)

    # 表にない年齢の区分、または運動の量は拒否する
    def test_rejects_unknown_group_or_activity(self):
        with self.assertRaises(ValueError):
            bento_portion_grams("乳児", "ふつう")
        with self.assertRaises(ValueError):
            bento_portion_grams("成人", "激しい")


if __name__ == "__main__":
    unittest.main()
