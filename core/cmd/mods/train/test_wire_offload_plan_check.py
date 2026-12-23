# wire_offload_plan_check の試験（unittest）。正常系（載る・退避先ありで載らない）、境界（model_gb と avail_gb が等しい）、退避先 none で載らない、範囲外（負・NaN・未知の退避先）、必須キー欠落、型違い（bool・文字列）、int を float として受けること、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_offload_plan_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["載るときに ok が True で problems が空になることを確かめる","載らず退避先が none の時に ok が False で「退避が必要」になることを確かめる","載らず退避先が cpu の時に ok が True になることを確かめる","model_gb と avail_gb が等しい時は載るとみなすことを確かめる","負・NaN の値や未知の退避先が neo 側の ValueError になることを確かめる","必須キー（model_gb・avail_gb・offload）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","float の引数に int を渡しても受け入れることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_offload_plan_check as wire


class TestWireOffloadPlanCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: モデルが利用可能メモリに載るなら ok が True で problems が空になる
    def test_run_fits_returns_ok(self):
        result = wire.run({"model_gb": 4.0, "avail_gb": 8.0, "offload": "none"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 載らず退避先が none なら ok が False で「退避が必要」が入る
    def test_run_not_fit_without_offload_reports_problem(self):
        result = wire.run({"model_gb": 16.0, "avail_gb": 8.0, "offload": "none"})
        self.assertEqual(result, {"ok": False, "problems": ["退避が必要"]})

    # 正常系: 載らなくても退避先が cpu なら ok が True になる
    def test_run_not_fit_with_cpu_offload_is_ok(self):
        result = wire.run({"model_gb": 16.0, "avail_gb": 8.0, "offload": "cpu"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 退避先が disk でも載らない時は ok が True になる
    def test_run_not_fit_with_disk_offload_is_ok(self):
        result = wire.run({"model_gb": 16.0, "avail_gb": 8.0, "offload": "disk"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: model_gb と avail_gb が等しい時は載るとみなし、退避先が none でも ok になる
    def test_run_equal_sizes_fit(self):
        result = wire.run({"model_gb": 8.0, "avail_gb": 8.0, "offload": "none"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"model_gb": -1.0, "avail_gb": 8.0, "offload": "none"})

    # 範囲外: NaN は有限でないため neo 側の ValueError になる
    def test_run_nan_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"model_gb": math.nan, "avail_gb": 8.0, "offload": "none"})

    # 範囲外: 未知の退避先は neo 側の ValueError になる
    def test_run_unknown_offload_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"model_gb": 4.0, "avail_gb": 8.0, "offload": "tape"})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（model_gb・avail_gb・offload）のどれかが無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        full = {"model_gb": 4.0, "avail_gb": 8.0, "offload": "none"}
        for key in full:
            with self.subTest(missing=key):
                partial = {k: v for k, v in full.items() if k != key}
                with self.assertRaises(ValueError):
                    wire.run(partial)

    # 型が違う時（bool）は数値の引数として ValueError にする
    def test_run_bool_for_numeric_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"model_gb": bad, "avail_gb": 8.0, "offload": "none"})

    # 型が違う時（数値を文字列で渡す・offload が str でない）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        with self.subTest(case="numeric as str"):
            with self.assertRaises(ValueError):
                wire.run({"model_gb": "4.0", "avail_gb": 8.0, "offload": "none"})
        with self.subTest(case="offload not str"):
            with self.assertRaises(ValueError):
                wire.run({"model_gb": 4.0, "avail_gb": 8.0, "offload": None})

    # float の引数に int を渡しても数値として受け入れ、結果が返る
    def test_run_accepts_int_for_float_slots(self):
        result = wire.run({"model_gb": 4, "avail_gb": 8, "offload": "none"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"model_gb": 4.0, "avail_gb": 8.0, "offload": "none"}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda model_gb, avail_gb, offload: True):
            out = wire.run({"model_gb": 4.0, "avail_gb": 8.0, "offload": "none"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"model_gb": 16.0, "avail_gb": 8.0, "offload": "none"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_offload_plan_check_op")


if __name__ == "__main__":
    unittest.main()
