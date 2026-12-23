# wire_toast_duration_check の試験（unittest）。正常系（範囲内の ok）、境界（1.0 と 10.0、int の受け入れ）、範囲外（problems を含む結果）、必須キー欠落、型違い（bool・文字列）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_toast_duration_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（1.0 から 10.0）なら ok が True になることを確かめる","境界の 1.0 と 10.0 が範囲内になることを確かめる","範囲外なら ok が False で problems に説明が入ることを確かめる","float の引数に int を渡しても受け付けることを確かめる","必須キー（seconds）が無い時に ValueError になることを確かめる","型が違う時（bool、文字列、None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_toast_duration_check as wire


class TestWireToastDurationCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（5.0 秒）なら ok が True で problems が空になる
    def test_run_ok_within_range(self):
        result = wire.run({"seconds": 5.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限の 1.0 秒は範囲内として ok になる
    def test_run_lower_bound_is_ok(self):
        result = wire.run({"seconds": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限の 10.0 秒は範囲内として ok になる
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"seconds": 10.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: int の 10 も float の引数として受け付け、範囲内として ok になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"seconds": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限より小さい 0.5 秒は ok が False で、問題の説明が一件入る
    def test_run_below_range_reports_problem(self):
        result = wire.run({"seconds": 0.5})
        self.assertEqual(result, {"ok": False, "problems": ["表示時間の範囲外"]})

    # 範囲外: 上限より大きい 11.0 秒は ok が False で、問題の説明が一件入る
    def test_run_above_range_reports_problem(self):
        result = wire.run({"seconds": 11.0})
        self.assertEqual(result, {"ok": False, "problems": ["表示時間の範囲外"]})

    # 必須キー（seconds）が無い時は ValueError にする
    def test_run_missing_seconds_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 5.0})

    # 省略: params を省略すると空の dict とみなされ、seconds が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（bool、文字列、None）は ValueError にする（bool は数値として扱わない）
    def test_run_wrong_type_raises_value_error(self):
        for bad in (True, False, "5", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seconds": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"seconds": 5.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda seconds: True):
            out = wire.run({"seconds": 5.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"seconds": 0.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_toast_duration_check_op")


if __name__ == "__main__":
    unittest.main()
