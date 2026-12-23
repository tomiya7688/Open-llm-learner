# wire_image_attach_limit_check の試験（unittest）。正常系（範囲内の境界 0 と 10）、範囲外（-1 と 11）、必須キー欠落、型違い（str・float・bool・None）、params の型違い（list・None）、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_image_attach_limit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["枚数が 0 と 10 の時（境界）に ok が True になることを確かめる","枚数が -1 と 11 の時（範囲外）に ok が False で問題が一件になることを確かめる","必須キー（count）が無い時に ValueError になることを確かめる","型が違う時（str・float・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると空の dict とみなされ、count が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_image_attach_limit_check as wire


class TestWireImageAttachLimitCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 境界: 枚数 0 は範囲内なので ok が True、問題の一覧は空になる
    def test_run_zero_is_ok(self):
        result = wire.run({"count": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 枚数 10 は範囲内の上限なので ok が True になる
    def test_run_ten_is_ok(self):
        result = wire.run({"count": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 枚数 -1 は下限の外なので ok が False で、問題が一件になる
    def test_run_negative_is_out_of_range(self):
        result = wire.run({"count": -1})
        self.assertEqual(result, {"ok": False, "problems": ["画像の枚数が範囲外"]})

    # 範囲外: 枚数 11 は上限の外なので ok が False で、問題が一件になる
    def test_run_eleven_is_out_of_range(self):
        result = wire.run({"count": 11})
        self.assertEqual(result, {"ok": False, "problems": ["画像の枚数が範囲外"]})

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 省略: params を省略すると空の dict とみなされ、count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str・float・None）は ValueError にする
    def test_run_non_int_count_raises_value_error(self):
        for bad in ("3", 2.5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # 型が違う時（bool）は int として扱わず ValueError にする
    def test_run_bool_count_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"count": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（関数を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count: True):
            out = wire.run({"count": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_image_attach_limit_check_op")


if __name__ == "__main__":
    unittest.main()
