# wire_swap_limit_check の試験（unittest）。正常系（ok・上限を超える）、境界（等しい値は ok）、整数の受け入れ、省略と非 dict の params、必須キー欠落、bool と文字列の型違い、neo 側の検査（負・有限でない値）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_swap_limit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["退避量が上限以下なら result が ok になることを確かめる","退避量が上限を超えるなら result が「上限を超える」になることを確かめる","等しい値は ok になることを確かめる","int の値を受け入れることを確かめる","params の省略・非 dict の時の例外を確かめる","必須キーの欠落を確かめる","bool と文字列の型違いを確かめる","負や有限でない値を neo 側の ValueError にすることを確かめる","非 dict の結果が {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_swap_limit_check as wire


class TestWireSwapLimitCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 退避量が上限より小さいなら result が「ok」になる
    def test_run_returns_ok_when_under_limit(self):
        result = wire.run({"offload_gb": 1.5, "limit_gb": 4.0})
        self.assertEqual(result, {"result": "ok"})

    # 範囲外: 退避量が上限を超えるなら result が「上限を超える」になる
    def test_run_returns_over_limit_when_above(self):
        result = wire.run({"offload_gb": 5.0, "limit_gb": 4.0})
        self.assertEqual(result, {"result": "上限を超える"})

    # 境界: 退避量と上限が等しい時は ok になる
    def test_run_equal_values_are_ok(self):
        result = wire.run({"offload_gb": 2.0, "limit_gb": 2.0})
        self.assertEqual(result, {"result": "ok"})

    # 境界: 退避量が 0 の時は上限が 0 でも ok になる
    def test_run_zero_offload_is_ok(self):
        result = wire.run({"offload_gb": 0, "limit_gb": 0})
        self.assertEqual(result, {"result": "ok"})

    # 整数の値は float の引数として受け入れる
    def test_run_accepts_int_values(self):
        result = wire.run({"offload_gb": 3, "limit_gb": 4})
        self.assertEqual(result, {"result": "ok"})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（offload_gb）が無い時は ValueError にする
    def test_run_missing_offload_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit_gb": 4.0})

    # 必須キー（limit_gb）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"offload_gb": 1.0})

    # 型違い: bool は数値の引数として ValueError にする（両方の slot で確かめる）
    def test_run_bool_values_raise_value_error(self):
        for params in (
            {"offload_gb": True, "limit_gb": 4.0},
            {"offload_gb": 1.0, "limit_gb": False},
        ):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型違い: 文字列の値は ValueError にする
    def test_run_string_values_raise_value_error(self):
        for bad in ("1.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"offload_gb": bad, "limit_gb": 4.0})

    # neo 側の検査: 負の値は neo の ValueError がそのまま出る
    def test_run_negative_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"offload_gb": -1.0, "limit_gb": 4.0})

    # neo 側の検査: 有限でない値（NaN・無限大）は neo の ValueError がそのまま出る
    def test_run_non_finite_values_raise_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"offload_gb": bad, "limit_gb": 4.0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1.0, 4.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda offload_gb, limit_gb: "ok"):
            out = wire.run({"offload_gb": 1.0, "limit_gb": 4.0})
        self.assertEqual(out, {"result": "ok"})

    # 戻り値が dict の時はそのまま返す（包まない）
    def test_run_passes_through_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda offload_gb, limit_gb: {"x": 1}):
            out = wire.run({"offload_gb": 1.0, "limit_gb": 4.0})
        self.assertEqual(out, {"x": 1})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"offload_gb": 5.0, "limit_gb": 4.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_swap_limit_check_op")


if __name__ == "__main__":
    unittest.main()
