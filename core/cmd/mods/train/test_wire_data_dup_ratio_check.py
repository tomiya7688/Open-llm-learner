# wire_data_dup_ratio_check の試験（unittest）。正常系（上限以下・上限超過）、境界（上限ちょうど・0.0・1.0）、範囲外（負の値・1.0 超過・NaN）、必須キー欠落、型違い（文字列・bool）、int の受け入れ、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_dup_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["重複が上限以下の時に ok が True で problems が空になることを確かめる","重複が上限を超える時に ok が False で問題が一件になることを確かめる","上限ちょうど（0.2）が ok になることを確かめる","範囲外（負・1.0 超過・NaN）の時に neo 側の ValueError になることを確かめる","必須キー（rate）が無い時に ValueError になることを確かめる","型が違う時（文字列・None・bool）に ValueError になることを確かめる","int が float に変換されて受け入れられることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_dup_ratio_check as wire


class TestWireDataDupRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 重複が上限以下なら ok が True で problems が空の結果を返す
    def test_run_ok_when_rate_below_limit(self):
        result = wire.run({"rate": 0.1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 重複が上限を超えると ok が False で「重複が多い」の問題を一件返す
    def test_run_problem_when_rate_above_limit(self):
        result = wire.run({"rate": 0.5})
        self.assertEqual(result, {"ok": False, "problems": ["重複が多い"]})

    # 境界: 上限ちょうど（0.2）は ok になる
    def test_run_limit_boundary_is_ok(self):
        result = wire.run({"rate": 0.2})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0.0 と 1.0 はどちらも有効な範囲内で、それぞれ ok と問題になる
    def test_run_range_endpoints(self):
        self.assertEqual(wire.run({"rate": 0.0}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"rate": 1.0}), {"ok": False, "problems": ["重複が多い"]})

    # 範囲外: 負の値・1.0 を超える値・NaN は neo 側の ValueError になる
    def test_run_out_of_range_raises_value_error(self):
        for bad in (-0.1, 1.5, float("nan")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # 必須キー（rate）が無い時は ValueError にする
    def test_run_missing_rate_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.1})

    # 省略: params を省略すると空の dict とみなされ、rate が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（文字列・None・リスト）は ValueError にする
    def test_run_non_numeric_rate_raises_value_error(self):
        for bad in ("0.1", None, [0.1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_rate_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # int は float に変換して受け入れられ、0 は ok、1 は問題になる
    def test_run_int_rate_is_converted_to_float(self):
        self.assertEqual(wire.run({"rate": 0}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"rate": 1}), {"ok": False, "problems": ["重複が多い"]})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"rate": 0.1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda rate: True):
            out = wire.run({"rate": 0.1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"rate": 0.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_dup_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
