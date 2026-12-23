# wire_prompt_set_size_check の試験（unittest）。正常系（件数が最小件数以上・ちょうど同数）、範囲外（件数不足で problems が一件）、境界（件数 0・最小件数 1）、仕様外の値（件数が負・最小件数が 0）、必須キー欠落、型違い（文字列・小数・None・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_prompt_set_size_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["件数が最小件数以上の時に ok が True で problems が空になることを確かめる","件数が最小件数に届かない時に ok が False で problems が一件になることを確かめる","件数と最小件数が同じ時に ok が True になることを確かめる","件数が 0 の時に最小件数 1 と比べて ok が False になることを確かめる","件数が負、または最小件数が 0 の時に neo 側の ValueError になることを確かめる","必須キー（count・min_count）が無い時に ValueError になることを確かめる","型が違う時（文字列・小数・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_prompt_set_size_check as wire


class TestWirePromptSetSizeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数が最小件数より多ければ ok が True で problems は空
    def test_run_ok_when_count_exceeds_min(self):
        result = wire.run({"count": 10, "min_count": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数と最小件数がちょうど同じなら ok が True
    def test_run_ok_when_count_equals_min(self):
        result = wire.run({"count": 5, "min_count": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が最小件数に届かなければ ok が False で problems が一件
    def test_run_reports_problem_when_count_below_min(self):
        result = wire.run({"count": 3, "min_count": 5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("3", result["problems"][0])
        self.assertIn("5", result["problems"][0])

    # 境界: 件数 0 で最小件数 1 なら届かないので ok が False
    def test_run_zero_count_below_min_one(self):
        result = wire.run({"count": 0, "min_count": 1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 件数 0 で最小件数も 1 以上なら範囲内の値として ok が False（ValueError ではない）
    def test_run_zero_count_is_not_value_error(self):
        result = wire.run({"count": 0, "min_count": 2})
        self.assertFalse(result["ok"])

    # 範囲外: 件数が負なら neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": -1, "min_count": 1})

    # 範囲外: 最小件数が 0 なら neo 側の ValueError がそのまま出る
    def test_run_min_count_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 3, "min_count": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"min_count": 5})

    # 必須キー（min_count）が無い時は ValueError にする
    def test_run_missing_min_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 5})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for bad in ("5", 2.5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad, "min_count": 1})
                with self.assertRaises(ValueError):
                    wire.run({"count": 1, "min_count": bad})

    # 型が違う時（bool）は整数の型違いとして ValueError にする
    def test_run_bool_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": True, "min_count": 1})
        with self.assertRaises(ValueError):
            wire.run({"count": 1, "min_count": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10, 5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count, min_count: True):
            out = wire.run({"count": 1, "min_count": 1})
        self.assertEqual(out, {"result": True})

    # 戻り値が dict の時は包まずそのまま返す
    def test_run_passes_dict_result_through(self):
        with mock.patch.object(wire, "_TARGET", lambda count, min_count: {"ok": True, "problems": []}):
            out = wire.run({"count": 1, "min_count": 1})
        self.assertEqual(out, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 3, "min_count": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_prompt_set_size_check_op")


if __name__ == "__main__":
    unittest.main()
