# wire_gpu_share_check の試験（unittest）。範囲内・境界・範囲外（下限未満・上限超過・nan）、int の受け入れ、bool・文字列・リストの型違い、必須キー欠落、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_gpu_share_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True と problems の空一覧になることを確かめる","下限 0.1 と上限 1.0 の境界が範囲内になることを確かめる","範囲外（下限未満・上限超過・nan）で ok が False と問題の一覧になることを確かめる","int の値を float の引数として受け入れることを確かめる","bool・文字列・リストの型違いで ValueError になることを確かめる","必須キー（share）が無い時と省略の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_gpu_share_check as wire


class TestWireGpuShareCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems が空になる
    def test_run_in_range_is_ok(self):
        self.assertEqual(wire.run({"share": 0.5}), {"ok": True, "problems": []})

    # 境界: 下限 0.1 と上限 1.0 はどちらも範囲内になる
    def test_run_boundaries_are_ok(self):
        for value in (0.1, 1.0):
            with self.subTest(value=value):
                self.assertEqual(wire.run({"share": value}), {"ok": True, "problems": []})

    # 受け入れ: int の値（1）は float の引数として範囲内になる
    def test_run_accepts_int_for_float_slot(self):
        self.assertEqual(wire.run({"share": 1}), {"ok": True, "problems": []})

    # 範囲外: 下限未満は ok が False で問題が一件の一覧になる
    def test_run_below_lower_bound_is_not_ok(self):
        out = wire.run({"share": 0.05})
        self.assertFalse(out["ok"])
        self.assertEqual(out["problems"], ["GPU 使用率の上限が範囲外"])

    # 範囲外: 上限超過は ok が False になる
    def test_run_above_upper_bound_is_not_ok(self):
        out = wire.run({"share": 1.5})
        self.assertFalse(out["ok"])
        self.assertEqual(len(out["problems"]), 1)

    # 範囲外: nan は比較が偽になるため範囲外として扱われる
    def test_run_nan_is_not_ok(self):
        out = wire.run({"share": math.nan})
        self.assertFalse(out["ok"])
        self.assertEqual(len(out["problems"]), 1)

    # 型違い: bool は数値として受け入れず ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"share": bad})

    # 型違い: 文字列は ValueError にする（数値の文字列も含む）
    def test_run_string_raises_value_error(self):
        for bad in ("0.5", "abc"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"share": bad})

    # 型違い: リストや None は ValueError にする
    def test_run_list_or_none_share_raises_value_error(self):
        for bad in ([0.5], None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"share": bad})

    # 必須キー（share）が無い時は ValueError にする
    def test_run_missing_share_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.5})

    # 省略: params を省略すると空の dict とみなされ、share が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"share": 0.5}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda share: True):
            out = wire.run({"share": 0.5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"share": 0.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_gpu_share_check_op")


if __name__ == "__main__":
    unittest.main()
