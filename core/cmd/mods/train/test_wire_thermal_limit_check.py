# wire_thermal_limit_check の試験（unittest）。正常系（上限未満・上限ちょうど・上限超え）、int の受け入れ、必須キー欠落、型違い（bool・文字列・None）、NaN の neo 側の ValueError、params の型違い、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_thermal_limit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["温度が上限未満の時に ok が True で problems が空になることを確かめる","上限ちょうどと上限超えの時に ok が False で「温度が高い」になることを確かめる","int の値を float の引数として受け入れることを確かめる","必須キー（temp・limit）が無い時に ValueError になることを確かめる","型が違う時（bool、文字列、None）に ValueError になることを確かめる","NaN の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時に空の dict として扱われ、必須キー欠落の ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_thermal_limit_check as wire


class TestWireThermalLimitCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 温度が上限未満なら ok が True で problems が空になる
    def test_run_below_limit_is_ok(self):
        result = wire.run({"temp": 40.0, "limit": 60.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 温度が上限ちょうどの時は上限以上として「温度が高い」になる
    def test_run_equal_to_limit_is_not_ok(self):
        result = wire.run({"temp": 60.0, "limit": 60.0})
        self.assertEqual(result, {"ok": False, "problems": ["温度が高い"]})

    # 範囲外: 温度が上限を超えた時は「温度が高い」になる
    def test_run_above_limit_is_not_ok(self):
        result = wire.run({"temp": 75.5, "limit": 60.0})
        self.assertEqual(result, {"ok": False, "problems": ["温度が高い"]})

    # 型: int の温度と上限は float の引数として受け入れられる
    def test_run_accepts_int_for_float_slots(self):
        result = wire.run({"temp": 30, "limit": 60})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 型: 整数どうしの境界（ちょうど上限）も int で同じ判定になる
    def test_run_int_equal_to_limit_is_not_ok(self):
        result = wire.run({"temp": 60, "limit": 60})
        self.assertEqual(result, {"ok": False, "problems": ["温度が高い"]})

    # 必須キー（temp）が無い時は ValueError にする
    def test_run_missing_temp_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 60.0})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"temp": 40.0})

    # 型が違う時（bool）は ValueError にする。bool は数値として扱わない
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"temp": True, "limit": 60.0})
        with self.assertRaises(ValueError):
            wire.run({"temp": 40.0, "limit": False})

    # 型が違う時（文字列や None）は ValueError にする
    def test_run_non_number_raises_value_error(self):
        for bad in ("40", None, [40.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"temp": bad, "limit": 60.0})
                with self.assertRaises(ValueError):
                    wire.run({"temp": 40.0, "limit": bad})

    # NaN の時は宣言の型には合うが、neo 側の ValueError がそのまま出る
    def test_run_nan_raises_value_error_from_neo(self):
        with self.assertRaises(ValueError):
            wire.run({"temp": float("nan"), "limit": 60.0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([40.0, 60.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda temp, limit: True):
            out = wire.run({"temp": 40.0, "limit": 60.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"temp": 75, "limit": 60}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_thermal_limit_check_op")


if __name__ == "__main__":
    unittest.main()
