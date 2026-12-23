# wire_power_cap_check の試験（unittest）。正常系（上限以下・超過）、境界（上限ちょうど）、int の受け付け、省略・非 dict の params、必須キー欠落、型違い（bool・文字列）、範囲外（負・1 未満・非有限）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_power_cap_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下なら ok が True で problems が空になることを確かめる","上限を超えると ok が False で「電力の上限超過」が入ることを確かめる","上限ちょうどは上限以下として ok になることを確かめる","float の欄に int を渡しても受け付けることを確かめる","params を省略した時と None・list の時の例外を確かめる","必須キー（watts・cap）が無い時に ValueError になることを確かめる","bool や文字列の型違いで ValueError になることを確かめる","負の消費電力、1 未満の上限、非有限な値で ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_power_cap_check as wire


class TestWirePowerCapCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 消費電力が上限以下なら ok が True で problems は空になる
    def test_run_ok_when_watts_below_cap(self):
        result = wire.run({"watts": 80.0, "cap": 100.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 消費電力が上限を超えると ok が False で「電力の上限超過」が一件入る
    def test_run_reports_over_cap(self):
        result = wire.run({"watts": 150.0, "cap": 100.0})
        self.assertEqual(result, {"ok": False, "problems": ["電力の上限超過"]})

    # 境界: 消費電力が上限ちょうどなら上限以下として ok が True になる
    def test_run_boundary_equal_is_ok(self):
        result = wire.run({"watts": 100.0, "cap": 100.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 消費電力が 0 の時も有効な値として ok になる
    def test_run_zero_watts_is_ok(self):
        result = wire.run({"watts": 0.0, "cap": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 型: float の欄に int を渡しても受け付ける
    def test_run_accepts_int_for_float_slots(self):
        result = wire.run({"watts": 50, "cap": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、watts が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が None の時は dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([100.0, 50.0])

    # 必須キー（watts）が無い時は ValueError にする
    def test_run_missing_watts_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"cap": 100.0})

    # 必須キー（cap）が無い時は ValueError にする
    def test_run_missing_cap_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"watts": 50.0})

    # 型違い: bool の消費電力は型違いとして ValueError にする
    def test_run_bool_watts_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"watts": True, "cap": 100.0})

    # 型違い: bool の上限は型違いとして ValueError にする
    def test_run_bool_cap_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"watts": 50.0, "cap": False})

    # 型違い: 文字列の値は ValueError にする
    def test_run_string_value_raises_value_error(self):
        for bad in ("50", None, [50.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"watts": bad, "cap": 100.0})

    # 範囲外: 負の消費電力は neo 側の ValueError がそのまま出る
    def test_run_negative_watts_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"watts": -1.0, "cap": 100.0})

    # 範囲外: 上限が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_cap_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"watts": 0.5, "cap": 0.5})

    # 範囲外: NaN や無限大は neo 側の ValueError がそのまま出る
    def test_run_non_finite_raises_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"watts": bad, "cap": 100.0})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda watts, cap: True):
            out = wire.run({"watts": 1.0, "cap": 2.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"watts": 150.0, "cap": 100.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_power_cap_check_op")


if __name__ == "__main__":
    unittest.main()
