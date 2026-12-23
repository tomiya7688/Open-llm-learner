# wire_image_seed_check の試験（unittest）。正常系（範囲内・範囲外）、境界（0 と 2147483647、範囲外の直前直後）、必須キー欠落、型違い（bool・float・str・None）、params の型違い（list・None・省略）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_image_seed_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内のシードで ok が True と problems の空一覧になることを確かめる","範囲外のシードで ok が False と「シードの範囲外」の一件になることを確かめる","境界（0 と 2147483647）が範囲内、-1 と 2147483648 が範囲外になることを確かめる","必須キー（seed）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_image_seed_check as wire


class TestWireImageSeedCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内のシードは ok が True で problems が空の dict になる
    def test_run_returns_ok_for_in_range_seed(self):
        result = wire.run({"seed": 42})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 負の値は ok が False で「シードの範囲外」の一件になる
    def test_run_reports_negative_seed_as_problem(self):
        result = wire.run({"seed": -1})
        self.assertEqual(result, {"ok": False, "problems": ["シードの範囲外"]})

    # 範囲外: 上限を超える値は ok が False で「シードの範囲外」の一件になる
    def test_run_reports_too_large_seed_as_problem(self):
        result = wire.run({"seed": 2147483648})
        self.assertEqual(result, {"ok": False, "problems": ["シードの範囲外"]})

    # 境界: 下限 0 は範囲内として扱う
    def test_run_accepts_lower_bound(self):
        result = wire.run({"seed": 0})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 上限 2147483647 は範囲内として扱う
    def test_run_accepts_upper_bound(self):
        result = wire.run({"seed": 2147483647})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 省略: params を省略すると空の dict とみなされ、seed が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（seed）が無い時は ValueError にする
    def test_run_missing_seed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 型が違う時（bool）は整数ではないので ValueError にする
    def test_run_bool_seed_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seed": bad})

    # 型が違う時（float・str・None）は ValueError にする
    def test_run_non_int_seed_raises_value_error(self):
        for bad in (1.5, "42", None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seed": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"seed": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda seed: True):
            out = wire.run({"seed": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"seed": 7}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_image_seed_check_op")


if __name__ == "__main__":
    unittest.main()
