# wire_chat_temperature_check の試験（unittest）。正常系・範囲外（下端・上端ちょうど、超過、負の値）、必須キー欠落、型違い（str・int・bool・None）、NaN、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_temperature_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["温度が範囲内の時に ok になることを確かめる","温度が範囲外の時に ok が False になり problems に一件入ることを確かめる","範囲の両端ちょうどは ok になることを確かめる","NaN は neo 側の ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（int・bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_temperature_check as wire


class TestWireChatTemperatureCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（中央付近）の温度は ok になり、problems は空になる
    def test_run_returns_ok_when_in_range(self):
        result = wire.run({"value": 0.7})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 上限を超えた温度は ok が False になり、「温度が範囲外」が一件入る
    def test_run_reports_problem_when_over_range(self):
        result = wire.run({"value": 2.5})
        self.assertEqual(result, {"ok": False, "problems": ["温度が範囲外"]})

    # 範囲外: 下限を下回る温度（負の値）も ok が False になる
    def test_run_reports_problem_when_under_range(self):
        result = wire.run({"value": -0.1})
        self.assertEqual(result, {"ok": False, "problems": ["温度が範囲外"]})

    # 境界: 下端 0.0 と上端 2.0 はちょうどでも許容され ok になる
    def test_run_accepts_both_edges(self):
        for value in (0.0, 2.0):
            with self.subTest(value=value):
                result = wire.run({"value": value})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上端のすぐ外側（2.0 より大きい最小に近い値）は範囲外になる
    def test_run_just_outside_upper_edge_is_out_of_range(self):
        result = wire.run({"value": 2.0000001})
        self.assertEqual(result, {"ok": False, "problems": ["温度が範囲外"]})

    # 範囲外: 無限大は範囲外として ok が False になる
    def test_run_infinity_is_out_of_range(self):
        result = wire.run({"value": float("inf")})
        self.assertEqual(result, {"ok": False, "problems": ["温度が範囲外"]})

    # 異常系: NaN は neo 側の ValueError がそのまま出る
    def test_run_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": float("nan")})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（value）が無い時は ValueError にする
    def test_run_missing_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"temperature": 0.7})

    # 型が違う時（float でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("0.7", None, ["a"], {"v": 1.0}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # int は float の型違いとして ValueError にする（neo 側の検査より前に止める）
    def test_run_int_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": 1})

    # bool は int の部分型だが、float としても型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": True})
        with self.assertRaises(ValueError):
            wire.run({"value": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.7])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda value: True):
            result = wire.run({"value": 1.0})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": 2.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_temperature_check_op")


if __name__ == "__main__":
    unittest.main()
