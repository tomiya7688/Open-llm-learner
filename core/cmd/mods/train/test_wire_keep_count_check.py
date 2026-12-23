# wire_keep_count_check の試験（unittest）。正常系（範囲内の ok）、境界（1 と 100）、範囲外（0・101・負数）、型違い（bool・float・文字列）、必須キー欠落、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_keep_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の count で ok が True になることを確かめる","境界の 1 と 100 が ok になることを確かめる","範囲外の 0・101・負数で ok が False と問題文一件になることを確かめる","bool・float・文字列の count が ValueError になることを確かめる","count が無い時、params を省略した時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_keep_count_check as wire


class TestWireKeepCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の count（5）は ok が True で problems が空になる
    def test_run_returns_ok_for_in_range_count(self):
        result = wire.run({"count": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限の 1 は ok になる
    def test_run_lower_bound_is_ok(self):
        self.assertEqual(wire.run({"count": 1}), {"ok": True, "problems": []})

    # 境界: 上限の 100 は ok になる
    def test_run_upper_bound_is_ok(self):
        self.assertEqual(wire.run({"count": 100}), {"ok": True, "problems": []})

    # 範囲外: 0 は全件削除になるため ok が False で問題文が一件になる
    def test_run_zero_is_out_of_range(self):
        result = wire.run({"count": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 101 は上限を超えるため ok が False になる
    def test_run_above_upper_bound_is_out_of_range(self):
        result = wire.run({"count": 101})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負数は ok が False になる
    def test_run_negative_count_is_out_of_range(self):
        result = wire.run({"count": -1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 型違い: bool（True・False）は int として扱わず ValueError にする
    def test_run_bool_count_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # 型違い: float（5.0）は int でないため ValueError にする
    def test_run_float_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 5.0})

    # 型違い: 文字列の数字（"5"）は int でないため ValueError にする
    def test_run_string_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": "5"})

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 5})

    # 省略: params を省略すると空の dict とみなされ、count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count: True):
            out = wire.run({"count": 5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_keep_count_check_op")


if __name__ == "__main__":
    unittest.main()
