# wire_summary_ratio_check の試験（unittest）。正常系（範囲内・境界）、範囲外（短すぎ・長すぎ）、neo 側の不正値、必須キー欠落、型違い（bool・文字列・小数）、params の型違い、非 dict の結果の包み、params が変更されないこと、省略、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_summary_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内で ok が True と問題の無い一覧になることを確かめる","境界の 0.05 と 0.5 が範囲に含まれることを確かめる","範囲外（短すぎ・長すぎ）で ok が False と問題の一覧になることを確かめる","必須キー（summary_len・source_len）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数）に ValueError になることを確かめる","neo 側の不正値（負の長さ・元の長さ 0）が ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_summary_ratio_check as wire


class TestWireSummaryRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 比が範囲内（0.2）なら ok が True で問題の一覧は空になる
    def test_run_in_range_returns_ok(self):
        result = wire.run({"summary_len": 20, "source_len": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 比がちょうど 0.05 の時は範囲に含まれる
    def test_run_lower_boundary_is_ok(self):
        result = wire.run({"summary_len": 5, "source_len": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 比がちょうど 0.5 の時は範囲に含まれる
    def test_run_upper_boundary_is_ok(self):
        result = wire.run({"summary_len": 50, "source_len": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外（短すぎ）: 比が 0.05 未満なら ok が False で問題が一件入る
    def test_run_too_short_reports_problem(self):
        result = wire.run({"summary_len": 4, "source_len": 100})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["要約の長さが範囲外"])

    # 範囲外（長すぎ）: 比が 0.5 を超えると ok が False で問題が一件入る
    def test_run_too_long_reports_problem(self):
        result = wire.run({"summary_len": 51, "source_len": 100})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["要約の長さが範囲外"])

    # 範囲外: 要約の長さが 0 の時は比が範囲外なので問題になる（neo 側は 0 を許す）
    def test_run_zero_summary_reports_problem(self):
        result = wire.run({"summary_len": 0, "source_len": 10})
        self.assertFalse(result["ok"])

    # 追加のキーは無視され、neo には渡らない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"summary_len": 20, "source_len": 100, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（summary_len）が無い時は ValueError にする
    def test_run_missing_summary_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"source_len": 100})

    # 必須キー（source_len）が無い時は ValueError にする
    def test_run_missing_source_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"summary_len": 20})

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"summary_len": True, "source_len": 100})
        with self.assertRaises(ValueError):
            wire.run({"summary_len": 20, "source_len": False})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("20", 20.0, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"summary_len": bad, "source_len": 100})

    # neo 側の検査: 負の要約の長さは ValueError になる
    def test_run_negative_summary_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"summary_len": -1, "source_len": 100})

    # neo 側の検査: 元の長さが 0 の時は ValueError になる
    def test_run_zero_source_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"summary_len": 0, "source_len": 0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"summary_len": 20, "source_len": 100}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda summary_len, source_len: 42):
            out = wire.run({"summary_len": 20, "source_len": 100})
        self.assertEqual(out, {"result": 42})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"summary_len": 4, "source_len": 100}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_summary_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
