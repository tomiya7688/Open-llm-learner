# wire_keep_bytes_check の試験（unittest）。正常系（範囲内・境界・int 入力）、範囲外（下限未満・上限超過・NaN・無限大）、省略と必須キー欠落、型違い（文字列・bool・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_keep_bytes_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True と空の problems になることを確かめる","0.1 と 10000 の境界が範囲内になることを確かめる","int の入力を数値として受け付けることを確かめる","範囲外（下限未満・上限超過）で ok が False と問題の説明になることを確かめる","NaN と無限大が有限性の問題になることを確かめる","params を省略した時と必須キーが無い時に ValueError になることを確かめる","型が違う時（文字列・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_keep_bytes_check as wire


class TestWireKeepBytesCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の float なら ok が True で problems が空になる
    def test_run_ok_for_value_in_range(self):
        result = wire.run({"keep_gb": 12.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: int の入力も数値として受け付ける
    def test_run_accepts_int_value(self):
        result = wire.run({"keep_gb": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0.1 と上限 10000 はどちらも範囲内になる
    def test_run_accepts_both_range_bounds(self):
        for value in (0.1, 10000):
            with self.subTest(value=value):
                self.assertTrue(wire.run({"keep_gb": value})["ok"])

    # 範囲外: 下限未満は ok が False になり、範囲の問題が一件入る
    def test_run_rejects_below_lower_bound(self):
        result = wire.run({"keep_gb": 0.05})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("0.1", result["problems"][0])

    # 範囲外: 上限超過は ok が False になる
    def test_run_rejects_above_upper_bound(self):
        result = wire.run({"keep_gb": 10001})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: NaN は有限性の問題として ok が False になる（ValueError にはしない）
    def test_run_nan_is_reported_as_problem(self):
        result = wire.run({"keep_gb": float("nan")})
        self.assertFalse(result["ok"])
        self.assertIn("有限", result["problems"][0])

    # 範囲外: 無限大も有限性の問題として ok が False になる
    def test_run_infinity_is_reported_as_problem(self):
        result = wire.run({"keep_gb": float("inf")})
        self.assertFalse(result["ok"])
        self.assertIn("有限", result["problems"][0])

    # 省略: params を省略すると空の dict とみなされ、keep_gb が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（keep_gb）が無い時は ValueError にする
    def test_run_missing_keep_gb_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 型が違う時（数値でない文字列・bool・None）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("1.0", True, False, None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"keep_gb": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"keep_gb": 1.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda keep_gb: True):
            out = wire.run({"keep_gb": 1.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"keep_gb": 2.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_keep_bytes_check_op")


if __name__ == "__main__":
    unittest.main()
