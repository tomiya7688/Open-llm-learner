# wire_data_dup_check の試験（unittest）。正常系（重複が上限以下・超過）、境界（rate と limit が等しい・0・1）、範囲外（0 未満・1 超過）、必須キー欠落、型違い（int・bool・文字列）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_dup_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["重複率が上限以下の時に ok が True で problems が空になることを確かめる","重複率が上限を超える時に ok が False で問題「重複が多い」になることを確かめる","rate と limit が等しい時は超過にならないことを確かめる","範囲外（0 未満・1 超過）の値は neo 側の ValueError になることを確かめる","必須キー（rate・limit）が無い時に ValueError になることを確かめる","型が違う時（int・bool・文字列）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_dup_check as wire


class TestWireDataDupCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 重複率が上限以下なら ok が True で problems が空になる
    def test_run_ok_when_rate_below_limit(self):
        result = wire.run({"rate": 0.1, "limit": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 重複率が上限を超えると ok が False で「重複が多い」が入る
    def test_run_problem_when_rate_above_limit(self):
        result = wire.run({"rate": 0.8, "limit": 0.5})
        self.assertEqual(result, {"ok": False, "problems": ["重複が多い"]})

    # 境界: rate と limit が等しい時は超過ではないので ok が True になる
    def test_run_ok_when_rate_equals_limit(self):
        result = wire.run({"rate": 0.5, "limit": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 両方とも 0.0 と 1.0 の端の値を受け付ける
    def test_run_accepts_boundary_values(self):
        self.assertEqual(wire.run({"rate": 0.0, "limit": 0.0}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"rate": 1.0, "limit": 1.0}), {"ok": True, "problems": []})

    # 境界: rate が 1.0 で limit が 0.0 の時は超過として ok が False になる
    def test_run_problem_at_full_rate_with_zero_limit(self):
        result = wire.run({"rate": 1.0, "limit": 0.0})
        self.assertEqual(result, {"ok": False, "problems": ["重複が多い"]})

    # 範囲外: 0 未満または 1 超過の値は neo 側の ValueError になる
    def test_run_out_of_range_raises_value_error(self):
        for bad in ({"rate": -0.1, "limit": 0.5}, {"rate": 1.5, "limit": 0.5}, {"rate": 0.5, "limit": -0.2}, {"rate": 0.5, "limit": 1.2}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run(bad)

    # 省略: params を省略すると空の dict とみなされ、rate が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（rate）が無い時は ValueError にする
    def test_run_missing_rate_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 0.5})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"rate": 0.5})

    # 型が違う時（int）は float として扱わず ValueError にする
    def test_run_int_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"rate": 1, "limit": 0.5})
        with self.assertRaises(ValueError):
            wire.run({"rate": 0.5, "limit": 0})

    # 型が違う時（bool）は float として扱わず ValueError にする
    def test_run_bool_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"rate": True, "limit": 0.5})
        with self.assertRaises(ValueError):
            wire.run({"rate": 0.5, "limit": False})

    # 型が違う時（文字列・None）は ValueError にする
    def test_run_non_float_value_raises_value_error(self):
        for bad in ("0.5", None, [0.5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad, "limit": 0.5})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5, 0.5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda rate, limit: True):
            out = wire.run({"rate": 0.1, "limit": 0.5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"rate": 0.8, "limit": 0.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_dup_check_op")


if __name__ == "__main__":
    unittest.main()
