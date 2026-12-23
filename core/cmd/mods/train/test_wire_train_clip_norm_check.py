# wire_train_clip_norm_check の試験（unittest）。正常系（範囲内）、境界（0.0 と 10.0）、範囲外（負・超過・NaN）、int の受け入れ、bool の拒否、必須キー欠落、型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_clip_norm_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","0.0 と 10.0 の境界で、0.0 は範囲外、10.0 は範囲内になることを確かめる","範囲外の値で ok が False と問題の一覧になることを確かめる","int を float として受け入れることを確かめる","bool を型違いとして ValueError にすることを確かめる","必須キー（clip_norm）が無い時に ValueError になることを確かめる","型が違う時（文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_train_clip_norm_check as wire


class TestWireTrainClipNormCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値（1.0）なら ok が True で problems は空の一覧になる
    def test_run_in_range_returns_ok(self):
        result = wire.run({"clip_norm": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限の 10.0 は範囲内なので ok が True になる
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"clip_norm": 10.0})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 下限の 0.0 は範囲外（0.0 より大きい必要がある）なので ok が False になる
    def test_run_lower_bound_zero_is_not_ok(self):
        result = wire.run({"clip_norm": 0.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 上限を超える 10.5 は ok が False で、問題が一件入る
    def test_run_above_upper_bound_lists_problem(self):
        result = wire.run({"clip_norm": 10.5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("10.5", result["problems"][0])

    # 範囲外: 負の値は ok が False になる
    def test_run_negative_is_not_ok(self):
        result = wire.run({"clip_norm": -1.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: NaN は比較が偽になるので範囲外として ok が False になる
    def test_run_nan_is_not_ok(self):
        result = wire.run({"clip_norm": float("nan")})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # int の受け入れ: 整数 5 は float に変換されて受け入れられ、ok が True になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"clip_norm": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # int の受け入れ: 整数 0 は float 0.0 として範囲外になり、ok が False になる
    def test_run_int_zero_is_not_ok(self):
        result = wire.run({"clip_norm": 0})
        self.assertFalse(result["ok"])

    # 型違い: bool（True と False）は型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"clip_norm": bad})

    # 必須キー: clip_norm が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い: 文字列・None は float ではないので ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("1.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"clip_norm": bad})

    # params の型違い: list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"clip_norm": 1.0}])

    # params の型違い: None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 包み: neo の戻り値が dict でない時は {"result": 値} に包む（neo の差し替えで確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda clip_norm: True):
            out = wire.run({"clip_norm": 1.0})
        self.assertEqual(out, {"result": True})

    # 不変: run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"clip_norm": 20}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 不変: 余分なキーは無視され、params の中身は変わらない
    def test_run_ignores_extra_keys(self):
        params = {"clip_norm": 2.5, "extra": "x"}
        before = copy.deepcopy(params)
        result = wire.run(params)
        self.assertEqual(result, {"ok": True, "problems": []})
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_clip_norm_check_op")


if __name__ == "__main__":
    unittest.main()
