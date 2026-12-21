# wire_data_empty_ratio_check の試験（unittest）。正常系（空の行が少ない・境界の同数）、範囲外（空の行が多い）、必須キー欠落、型違い（bool・文字列・None）、int と float の受け付け、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_empty_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["空の行数が全行数以下なら ok が True になることを確かめる","空の行数と全行数が同じ時も ok が True になることを確かめる","空の行数が全行数を超えたら ok が False と問題の文字列になることを確かめる","必須キー（empty_count・total_count）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","int と float を受け付け、float は neo 側で TypeError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_empty_ratio_check as wire


class TestWireDataEmptyRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空の行が全行より少ない時は ok が True で問題が空になる
    def test_run_ok_when_empty_below_total(self):
        result = wire.run({"empty_count": 2, "total_count": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空の行数と全行数が同じ時は ok が True になる（超えていない）
    def test_run_ok_when_empty_equals_total(self):
        result = wire.run({"empty_count": 5, "total_count": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空の行数が全行数を超えたら ok が False になり、問題の文字列が一件入る
    def test_run_reports_problem_when_empty_exceeds_total(self):
        result = wire.run({"empty_count": 7, "total_count": 3})
        self.assertEqual(result, {"ok": False, "problems": ["空の行の割合が多い"]})

    # 境界: 空の行数が 0 で全行数が 1 の時は ok が True になる（下限の組み合わせ）
    def test_run_minimum_values_are_ok(self):
        result = wire.run({"empty_count": 0, "total_count": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 数値: float の値は受け付けられるが、neo 側が int を要求するので TypeError になる
    def test_run_float_value_reaches_neo_and_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run({"empty_count": 1.0, "total_count": 4})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（empty_count）が無い時は ValueError にする
    def test_run_missing_empty_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total_count": 3})

    # 必須キー（total_count）が無い時は ValueError にする
    def test_run_missing_total_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"empty_count": 3})

    # 型が違う時（bool）は ValueError にする（True を 1 として扱わない）
    def test_run_bool_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"empty_count": True, "total_count": 3})
        with self.assertRaises(ValueError):
            wire.run({"empty_count": 1, "total_count": False})

    # 型が違う時（文字列・None など int と float 以外）は ValueError にする
    def test_run_non_numeric_value_raises_value_error(self):
        for bad in ("3", None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"empty_count": bad, "total_count": 3})

    # 範囲外: 値が範囲外（負の空の行数）の時は neo 側の ValueError がそのまま出る
    def test_run_negative_empty_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"empty_count": -1, "total_count": 3})

    # 範囲外: 全行数が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_total_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"empty_count": 0, "total_count": 0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"empty_count": 1, "total_count": 2}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda empty_count, total_count: True):
            out = wire.run({"empty_count": 1, "total_count": 2})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"empty_count": 7, "total_count": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_empty_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
