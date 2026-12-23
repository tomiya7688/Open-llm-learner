# wire_zoom_range_check の試験（unittest）。正常系（範囲内の境界と代表値）、範囲外（問題の説明が付く）、必須キー欠落、型違い（bool・float・str）、params の型違い（list・None）、省略、非 dict の結果の包み、dict の結果の素通し、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_zoom_range_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の境界（50 と 200）と代表値（100）が ok になることを確かめる","範囲外（49 と 201）が ok False と問題の説明になることを確かめる","zoom が無い時に ValueError になることを確かめる","zoom が bool・float・str の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると zoom が無い扱いで ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_zoom_range_check as wire


class TestWireZoomRangeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲の下限 50 は ok になる
    def test_lower_bound_is_ok(self):
        self.assertEqual(wire.run({"zoom": 50}), {"ok": True, "problems": []})

    # 正常系: 範囲の上限 200 は ok になる
    def test_upper_bound_is_ok(self):
        self.assertEqual(wire.run({"zoom": 200}), {"ok": True, "problems": []})

    # 正常系: 範囲内の代表値 100 は ok になる
    def test_typical_value_is_ok(self):
        self.assertEqual(wire.run({"zoom": 100}), {"ok": True, "problems": []})

    # 範囲外: 下限より一つ小さい 49 は ok False と問題の説明になる
    def test_below_lower_bound_reports_problem(self):
        self.assertEqual(
            wire.run({"zoom": 49}),
            {"ok": False, "problems": ["拡大率の範囲外"]},
        )

    # 範囲外: 上限より一つ大きい 201 は ok False と問題の説明になる
    def test_above_upper_bound_reports_problem(self):
        self.assertEqual(
            wire.run({"zoom": 201}),
            {"ok": False, "problems": ["拡大率の範囲外"]},
        )

    # 必須キー（zoom）が無い時は ValueError にする
    def test_missing_zoom_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 100})

    # 省略: params を省略すると空の dict とみなされ、zoom が無いので ValueError になる
    def test_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（bool）は整数の型違いとして ValueError にする
    def test_bool_zoom_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"zoom": bad})

    # 型が違う時（float や str）は ValueError にする
    def test_non_int_zoom_raises_value_error(self):
        for bad in (100.0, "100", None, [100]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"zoom": bad})

    # params が list の時は dict ではないので TypeError にする
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([100])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda zoom: 7):
            out = wire.run({"zoom": 100})
        self.assertEqual(out, {"result": 7})

    # 戻り値が dict の時は包まず、そのまま返す（neo の戻り値を差し替えて確かめる）
    def test_passes_through_dict_result(self):
        sentinel = {"ok": True, "problems": [], "extra": 1}
        with mock.patch.object(wire, "_TARGET", lambda zoom: sentinel):
            out = wire.run({"zoom": 100})
        self.assertIs(out, sentinel)

    # 余分なキーは無視され、zoom だけで判定される
    def test_extra_keys_are_ignored(self):
        self.assertEqual(
            wire.run({"zoom": 150, "other": "x"}),
            {"ok": True, "problems": []},
        )

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"zoom": 49, "other": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_zoom_range_check_op")


if __name__ == "__main__":
    unittest.main()
