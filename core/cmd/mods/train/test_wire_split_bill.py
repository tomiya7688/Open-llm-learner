"""wire_split_bill の配線を確かめる単体試験。

正常系、dict 以外の入力、キー欠落、params が変わらないことを確かめる。
"""

import copy
import unittest

from calc_tools import split_bill
from wire_split_bill import OP_NAME, run


# 試験用の正常なパラメータ。
_PARAMS = {"total": 1000, "people": 3, "mode": "切り捨て", "unit": 1}


# {"責務":"wire_split_bill の run の試験をまとめる",
#  "処理":["正常系の戻り値を split_bill の結果と比べる","不正な入力の例外を確かめる","params が変わらないことを確かめる"],
#  "引数":{},
#  "戻り値":"なし（unittest が結果を報告する）",
#  "副作用":"なし",
#  "エラー":"試験が失敗すると AssertionError を出す",
#  "補足":["試験は unittest の標準機能だけで書く"]}
class WireSplitBillTest(unittest.TestCase):
    # 正常な入力で、戻り値が split_bill の結果を shares に入れたものと一致することを確かめる。
    def test_normal_result_matches_split_bill(self):
        expected = split_bill(1000, 3, "切り捨て", 1)
        self.assertEqual(run(dict(_PARAMS)), {"shares": expected})

    # dict 以外の入力で TypeError になることを確かめる。
    def test_non_dict_raises_type_error(self):
        for bad in (None, [1000, 3], "1000", 1000):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # 必須キーが欠けたときに ValueError になることを確かめる。
    def test_missing_key_raises_value_error(self):
        for key in ("total", "people", "mode", "unit"):
            with self.subTest(missing=key):
                params = dict(_PARAMS)
                del params[key]
                with self.assertRaises(ValueError):
                    run(params)

    # run の呼び出しで params の内容が変わらないことを確かめる。
    def test_params_are_not_modified(self):
        params = dict(_PARAMS)
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)

    # OP_NAME の値が仕様どおりであることを確かめる。
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_split_bill_op")


if __name__ == "__main__":
    unittest.main()
