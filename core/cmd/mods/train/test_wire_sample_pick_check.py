# wire_sample_pick_check の試験（unittest）。正常系（範囲内で ok）、範囲外（件数が 0 や母数超過）、境界（1 と母数ちょうど）、必須キー欠落、型違い（文字列・小数・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_sample_pick_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の件数で ok が True と problems の空を返すことを確かめる","件数が 0 や母数を超える時に ok が False と範囲外の説明を返すことを確かめる","件数と母数がちょうど境界（1 と母数）の時に ok が True になることを確かめる","必須キー（pick_count・population）が無い時に ValueError になることを確かめる","型が違う時（文字列・小数・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_sample_pick_check as wire


class TestWireSamplePickCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の件数なら ok が True、problems は空になる
    def test_run_ok_when_in_range(self):
        result = wire.run({"pick_count": 3, "population": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数が 1 で母数と同じ時は範囲内として ok になる
    def test_run_pick_one_population_one_is_ok(self):
        result = wire.run({"pick_count": 1, "population": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数が母数ちょうどの時は範囲内として ok になる
    def test_run_pick_equals_population_is_ok(self):
        result = wire.run({"pick_count": 10, "population": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が 0 の時は ok が False になり、範囲外の説明が一件入る
    def test_run_zero_pick_is_out_of_range(self):
        result = wire.run({"pick_count": 0, "population": 10})
        self.assertEqual(result, {"ok": False, "problems": ["件数が範囲外"]})

    # 範囲外: 件数が負の時も ok が False になる
    def test_run_negative_pick_is_out_of_range(self):
        result = wire.run({"pick_count": -2, "population": 10})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["件数が範囲外"])

    # 範囲外: 件数が母数を超える時は ok が False になる
    def test_run_pick_over_population_is_out_of_range(self):
        result = wire.run({"pick_count": 11, "population": 10})
        self.assertEqual(result, {"ok": False, "problems": ["件数が範囲外"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（pick_count）が無い時は ValueError にする
    def test_run_missing_pick_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"population": 10})

    # 必須キー（population）が無い時は ValueError にする
    def test_run_missing_population_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"pick_count": 3})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for bad in ("3", 1.5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"pick_count": bad, "population": 10})
                with self.assertRaises(ValueError):
                    wire.run({"pick_count": 3, "population": bad})

    # 型が違う時（bool）は整数の型違いとして ValueError にする
    def test_run_bool_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"pick_count": True, "population": 10})
        with self.assertRaises(ValueError):
            wire.run({"pick_count": 3, "population": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([3, 10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda pick_count, population: True):
            out = wire.run({"pick_count": 3, "population": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"pick_count": 11, "population": 10}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_sample_pick_check_op")


if __name__ == "__main__":
    unittest.main()
