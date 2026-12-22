# wire_fan_percent_check の試験（unittest）。正常系（範囲内）、境界（0 と 100）、範囲外（負・超過）、必須キー欠落、省略、型違い（bool・float・str）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_fan_percent_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","範囲の境界（0 と 100）が範囲内になることを確かめる","範囲外（負・超過）で ok が False と「範囲外」の問題になることを確かめる","必須キー（percent）が無い時に ValueError になることを確かめる","params を省略すると空の dict とみなされ、percent が無いので ValueError になることを確かめる","型が違う時（bool・float・str）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_fan_percent_check as wire


class TestWireFanPercentCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems が空の dict を返す
    def test_run_in_range_is_ok(self):
        result = wire.run({"percent": 50})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0 と 100 は範囲内として ok が True になる
    def test_run_boundaries_are_ok(self):
        for value in (0, 100):
            with self.subTest(value=value):
                self.assertEqual(wire.run({"percent": value}), {"ok": True, "problems": []})

    # 範囲外: 負の値は ok が False になり「範囲外」の問題が一件入る
    def test_run_negative_is_out_of_range(self):
        result = wire.run({"percent": -1})
        self.assertEqual(result, {"ok": False, "problems": ["範囲外"]})

    # 範囲外: 100 を超える値は ok が False になり「範囲外」の問題が一件入る
    def test_run_over_max_is_out_of_range(self):
        result = wire.run({"percent": 101})
        self.assertEqual(result, {"ok": False, "problems": ["範囲外"]})

    # 省略: params を省略すると空の dict とみなされ、percent が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（percent）が無い時は ValueError にする
    def test_run_missing_percent_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 10})

    # 型が違う時（bool）は整数として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"percent": bad})

    # 型が違う時（float）は int を期待する引数なので ValueError にする
    def test_run_float_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"percent": 50.0})

    # 型が違う時（str や None）は ValueError にする
    def test_run_str_and_none_raise_value_error(self):
        for bad in ("50", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"percent": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"percent": 10}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda percent: True):
            out = wire.run({"percent": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"percent": 120}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_fan_percent_check_op")


if __name__ == "__main__":
    unittest.main()
