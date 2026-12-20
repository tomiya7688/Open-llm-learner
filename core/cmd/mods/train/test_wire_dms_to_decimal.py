"""wire_dms_to_decimal.run の試験（unittest）。"""

import unittest
from decimal import Decimal

from coordinate_tools import dms_to_decimal
from wire_dms_to_decimal import OP_NAME, run


# {"責務":{"WireDmsToDecimalTest":"run の正常系・型検査・キー欠落・非破壊性を確かめる"},
#  "処理":["正常系で dms_to_decimal の結果と一致するか確かめる","dict 以外で TypeError になるか確かめる","キー欠落で ValueError になるか確かめる","params が変化しないか確かめる"],
#  "引数":{},
#  "戻り値":"なし（unittest.TestCase）",
#  "副作用":{},
#  "エラー":{"AssertionError":"期待と異なる場合"}}
class WireDmsToDecimalTest(unittest.TestCase):

    # 正常系: 戻り値の decimal が dms_to_decimal の結果と一致することを確かめる
    def test_run_matches_dms_to_decimal(self):
        params = {"degrees": 35, "minutes": 30, "seconds": 0, "hemisphere": "S"}
        expected = dms_to_decimal(35, 30, 0, "S")
        result = run(params)
        self.assertEqual(result, {"decimal": expected})
        self.assertEqual(result["decimal"], Decimal("-35.500000"))

    # 型検査: dict でない入力は TypeError になることを確かめる
    def test_non_dict_raises_type_error(self):
        for bad in (None, [35, 30, 0, "N"], "35,30,0,N", 42):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # キー欠落: 必要なキーが一つでも無ければ ValueError になることを確かめる
    def test_missing_key_raises_value_error(self):
        full = {"degrees": 10, "minutes": 0, "seconds": 0, "hemisphere": "E"}
        for key in full:
            params = {k: v for k, v in full.items() if k != key}
            with self.subTest(missing=key):
                with self.assertRaises(ValueError):
                    run(params)

    # 非破壊性: run の前後で params の内容が変わらないことを確かめる
    def test_params_are_not_modified(self):
        params = {"degrees": 139, "minutes": 45, "seconds": 12.5, "hemisphere": "E"}
        before = dict(params)
        run(params)
        self.assertEqual(params, before)

    # 補足: OP_NAME の値が仕様どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_dms_to_decimal_op")


if __name__ == "__main__":
    unittest.main()
