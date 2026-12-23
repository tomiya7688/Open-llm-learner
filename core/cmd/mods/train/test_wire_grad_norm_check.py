# wire_grad_norm_check の試験（unittest）。正常系（上限以下・上限超え）、境界（上限と同じ値・整数の受け入れ）、範囲外（負・無限大・上限が 0 以下）、必須キー欠落、bool と文字列の型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_grad_norm_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下の時に ok が True で problems が空になることを確かめる","上限を超えた時に ok が False になり問題の説明が入ることを確かめる","上限と同じ値は ok になることを確かめる","整数の値は float の引数として受け入れられることを確かめる","bool・文字列・None は ValueError にすることを確かめる","必須キー（grad_norm・limit）が無い時に ValueError になることを確かめる","範囲外（負・無限大・上限が 0 以下）は neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_grad_norm_check as wire


class TestWireGradNormCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 上限以下なら ok が True で problems が空になる
    def test_run_ok_when_below_limit(self):
        result = wire.run({"grad_norm": 0.5, "limit": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 上限を超えた時は ok が False で「勾配が大きすぎる」が入る
    def test_run_problem_when_above_limit(self):
        result = wire.run({"grad_norm": 2.0, "limit": 1.0})
        self.assertEqual(result, {"ok": False, "problems": ["勾配が大きすぎる"]})

    # 境界: 上限と同じ値は ok とする
    def test_run_equal_to_limit_is_ok(self):
        result = wire.run({"grad_norm": 1.0, "limit": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 勾配ノルム 0 は ok とする（0 以上が有効）
    def test_run_zero_grad_norm_is_ok(self):
        result = wire.run({"grad_norm": 0.0, "limit": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 整数の値は float の引数として受け入れる
    def test_run_accepts_int_for_float_slots(self):
        result = wire.run({"grad_norm": 3, "limit": 2})
        self.assertEqual(result, {"ok": False, "problems": ["勾配が大きすぎる"]})

    # 範囲外: 勾配ノルムが負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_grad_norm_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"grad_norm": -0.1, "limit": 1.0})

    # 範囲外: 上限が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"grad_norm": 0.5, "limit": 0})

    # 範囲外: 無限大や NaN は有限でないので neo 側の ValueError にする
    def test_run_non_finite_values_raise_value_error(self):
        for bad in (float("inf"), float("nan")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"grad_norm": bad, "limit": 1.0})
                with self.assertRaises(ValueError):
                    wire.run({"grad_norm": 0.5, "limit": bad})

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"grad_norm": True, "limit": 1.0})
        with self.assertRaises(ValueError):
            wire.run({"grad_norm": 0.5, "limit": False})

    # 型が違う時（文字列や None）は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("0.5", None, [0.5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"grad_norm": bad, "limit": 1.0})

    # 必須キーが無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 1.0})
        with self.assertRaises(ValueError):
            wire.run({"grad_norm": 0.5})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5, 1.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda grad_norm, limit: True):
            out = wire.run({"grad_norm": 0.5, "limit": 1.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"grad_norm": 2, "limit": 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_grad_norm_check_op")


if __name__ == "__main__":
    unittest.main()
