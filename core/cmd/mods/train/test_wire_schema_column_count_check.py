# wire_schema_column_count_check の試験（unittest）。正常系（範囲内の ok）、境界（1 と 64 は ok、0 と 65 は範囲外）、範囲外の問題、負の値、必須キー欠落、型違い（str・float・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_schema_column_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の count で ok が True になることを確かめる","境界（1 と 64）が ok になることを確かめる","範囲外（0 と 65）が ok False と問題の一覧になることを確かめる","負の値が neo 側の ValueError になることを確かめる","必須キー（count）が無い時に ValueError になることを確かめる","型が違う時（str・float・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params の省略が count 欠落の ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_schema_column_count_check as wire


class TestWireSchemaColumnCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の count（10）なら ok が True で問題の一覧は空になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"count": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限の 1 は ok になる
    def test_run_lower_bound_one_is_ok(self):
        result = wire.run({"count": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限の 64 は ok になる
    def test_run_upper_bound_64_is_ok(self):
        result = wire.run({"count": 64})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 は ok が False で「項目数の範囲外」の一件になる
    def test_run_zero_is_out_of_range(self):
        result = wire.run({"count": 0})
        self.assertEqual(result, {"ok": False, "problems": ["項目数の範囲外"]})

    # 範囲外: 65 は ok が False で「項目数の範囲外」の一件になる
    def test_run_65_is_out_of_range(self):
        result = wire.run({"count": 65})
        self.assertEqual(result, {"ok": False, "problems": ["項目数の範囲外"]})

    # 異常系: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": -1})

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 5})

    # 型が違う時（str・float・bool）は ValueError にする（bool は整数として扱わない）
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("10", 1.0, None, True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # params が省略された時は空の dict とみなされ、count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"count": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count: 42):
            out = wire.run({"count": 1})
        self.assertEqual(out, {"result": 42})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 65}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_schema_column_count_check_op")


if __name__ == "__main__":
    unittest.main()
