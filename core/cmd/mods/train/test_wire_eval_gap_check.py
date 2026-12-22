# wire_eval_gap_check の試験（unittest）。正常系（範囲内・境界 0 と 100）、範囲外（負・100 超）、int の受け入れ、bool・文字列・None の型違い、必須キー欠落、省略時、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eval_gap_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の gap で ok が True と空の problems になることを確かめる","境界（0 と 100）が範囲内になることを確かめる","範囲外（負・100 超）で ok が False と問題の一覧になることを確かめる","int を float の枠に受け入れることを確かめる","bool・文字列・None の時に ValueError になることを確かめる","必須キー（gap）が無い時と params 省略時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_eval_gap_check as wire


class TestWireEvalGapCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の gap なら ok が True で問題の一覧は空になる
    def test_run_returns_ok_inside_range(self):
        result = wire.run({"gap": 50.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0 は範囲内として ok になる
    def test_run_zero_is_ok(self):
        self.assertEqual(wire.run({"gap": 0.0}), {"ok": True, "problems": []})

    # 境界: 100 は範囲内として ok になる
    def test_run_hundred_is_ok(self):
        self.assertEqual(wire.run({"gap": 100.0}), {"ok": True, "problems": []})

    # 範囲外: 100 を超えると ok が False になり、問題は一件になる
    def test_run_above_range_reports_problem(self):
        result = wire.run({"gap": 100.5})
        self.assertEqual(result, {"ok": False, "problems": ["差が範囲外"]})

    # 範囲外: 負の値は ok が False になる
    def test_run_negative_reports_problem(self):
        result = wire.run({"gap": -0.1})
        self.assertEqual(result, {"ok": False, "problems": ["差が範囲外"]})

    # int は float の枠に受け入れられ、範囲内なら ok になる
    def test_run_accepts_int_for_float_slot(self):
        self.assertEqual(wire.run({"gap": 10}), {"ok": True, "problems": []})

    # bool は数値の型違いとして ValueError にする（True は 1 として扱わない）
    def test_run_bool_gap_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"gap": bad})

    # 型違い: 文字列の gap は ValueError にする
    def test_run_string_gap_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"gap": "10"})

    # 型違い: None の gap は ValueError にする
    def test_run_none_gap_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"gap": None})

    # 必須キー（gap）が無い時は ValueError にする
    def test_run_missing_gap_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 省略: params を省略すると空の dict とみなされ、gap が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 余分なキーは無視され、gap だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"gap": 5.0, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"gap": 1.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda gap: True):
            out = wire.run({"gap": 1.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"gap": 150.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eval_gap_check_op")


if __name__ == "__main__":
    unittest.main()
