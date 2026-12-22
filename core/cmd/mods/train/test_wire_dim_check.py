# wire_dim_check の試験（unittest）。正常系（割り切れる・割り切れない）、範囲外（dim・heads が 1 未満）、heads が 0 の時にゼロ除算しないこと、必須キー欠落、型違い（bool・float・str）、省略時と params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_dim_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["割り切れる組み合わせで ok が True になることを確かめる","割り切れない組み合わせで problems に割り切れない旨が入ることを確かめる","dim や heads が 1 未満の時に problems に範囲違反が入ることを確かめる","heads が 0 の時に例外にならず範囲違反だけ報告することを確かめる","必須キー（dim・heads）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると空の dict とみなされ ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_dim_check as wire


class TestWireDimCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: dim が heads で割り切れ、両方が 1 以上なら ok が True で problems は空
    def test_run_ok_when_divisible(self):
        result = wire.run({"dim": 8, "heads": 2})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: dim と heads が同じ値（割り切れる境界）でも ok が True になる
    def test_run_ok_when_dim_equals_heads(self):
        result = wire.run({"dim": 4, "heads": 4})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 割り切れない時は problems に割り切れない旨が一件入り、ok が False になる
    def test_run_reports_non_divisible(self):
        result = wire.run({"dim": 7, "heads": 2})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["dim が heads で割り切れません: 7 % 2 = 1"])

    # 範囲外: dim が 0 の時は 1 以上の違反を報告する
    def test_run_reports_dim_below_one(self):
        result = wire.run({"dim": 0, "heads": 1})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["dim は 1 以上にしてください: 0"])

    # 範囲外: heads が負の時は 1 以上の違反を報告し、割り切れ判定はしない
    def test_run_reports_negative_heads_without_divisibility_check(self):
        result = wire.run({"dim": 6, "heads": -2})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["heads は 1 以上にしてください: -2"])

    # 境界: heads が 0 の時はゼロ除算を起こさず、範囲違反だけを報告する
    def test_run_heads_zero_does_not_divide_by_zero(self):
        result = wire.run({"dim": 8, "heads": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["heads は 1 以上にしてください: 0"])

    # 範囲外: dim と heads の両方が 1 未満なら、問題が二件入る
    def test_run_reports_both_values_below_one(self):
        result = wire.run({"dim": 0, "heads": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 省略: params を省略すると空の dict とみなされ、dim が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（dim）が無い時は ValueError にする
    def test_run_missing_dim_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"heads": 2})

    # 必須キー（heads）が無い時は ValueError にする
    def test_run_missing_heads_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"dim": 8})

    # 型違い: bool は整数として扱わず、dim・heads のどちらでも ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"dim": True, "heads": 1})
        with self.assertRaises(ValueError):
            wire.run({"dim": 4, "heads": False})

    # 型違い: float や str は ValueError にする
    def test_run_non_int_types_raise_value_error(self):
        for bad in (2.0, "2", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"dim": bad, "heads": 1})
                with self.assertRaises(ValueError):
                    wire.run({"dim": 4, "heads": bad})

    # 余分なキーは無視され、必要なキーだけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"dim": 6, "heads": 3, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"dim": 8, "heads": 2}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（check_dim の代わりに差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda dim, heads: [dim, heads]):
            out = wire.run({"dim": 8, "heads": 2})
        self.assertEqual(out, {"result": [8, 2]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"dim": 7, "heads": 2}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_dim_check_op")


if __name__ == "__main__":
    unittest.main()
