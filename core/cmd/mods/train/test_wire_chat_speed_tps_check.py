# wire_chat_speed_tps_check の試験（unittest）。正常系・範囲内の境界（0.1 と 1000.0 ちょうど）・範囲外（下限未満、上限超過、NaN）・必須キー欠落・型違い（int・str・None・bool）・params の型違い・非 dict の結果の包み・params が変更されないこと・OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_speed_tps_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["生成の速さが範囲内の時に ok になることを確かめる","範囲外（下限未満・上限超過・NaN）の時に ok が False になり problems に一件入ることを確かめる","範囲の境界ちょうどは ok になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（int・str・None・bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_speed_tps_check as wire


class TestWireChatSpeedTpsCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の速さ（10.0）は ok になり、problems は空になる
    def test_run_returns_ok_when_in_range(self):
        result = wire.run({"speed": 10.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限 0.1 未満は ok が False になり、「生成の速さが範囲外です」が一件入る
    def test_run_reports_problem_when_below_range(self):
        result = wire.run({"speed": 0.05})
        self.assertEqual(result, {"ok": False, "problems": ["生成の速さが範囲外です"]})

    # 範囲外: 上限 1000 を超えた時は ok が False になり、problems に一件入る
    def test_run_reports_problem_when_above_range(self):
        result = wire.run({"speed": 1000.5})
        self.assertEqual(result, {"ok": False, "problems": ["生成の速さが範囲外です"]})

    # 範囲外: NaN は範囲判定より前に範囲外として扱われ、ok が False になる
    def test_run_reports_problem_for_nan(self):
        result = wire.run({"speed": float("nan")})
        self.assertEqual(result, {"ok": False, "problems": ["生成の速さが範囲外です"]})

    # 境界: 下限 0.1 と上限 1000.0 ちょうどは許容され ok になる
    def test_run_accepts_range_boundaries(self):
        for value in (0.1, 1000.0):
            with self.subTest(speed=value):
                result = wire.run({"speed": value})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（speed）が無い時は ValueError にする
    def test_run_missing_speed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"tps": 10.0})

    # 型が違う時（float でない値）は ValueError にする。int の 10 も float 限定のため型違いにする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (10, "10.0", None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"speed": bad})

    # bool は int の部分型だが float ではないので、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"speed": True})
        with self.assertRaises(ValueError):
            wire.run({"speed": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda speed: True):
            result = wire.run({"speed": 1.0})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"speed": 10.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_speed_tps_check_op")


if __name__ == "__main__":
    unittest.main()
