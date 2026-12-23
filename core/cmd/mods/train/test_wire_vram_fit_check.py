# wire_vram_fit_check の試験（unittest）。正常系（収まる・収まらない）、境界（0.9 倍ちょうど）、int の受け入れ、負・有限でない値、必須キー欠落、型違い（文字列・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_vram_fit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["モデルが VRAM の 0.9 倍以下の時に \"ok\" になり、結果が {\"result\": \"ok\"} に包まれることを確かめる","モデルが VRAM の 0.9 倍を超える時に \"VRAM に収まらない\" になることを確かめる","int の値を float の引数として受け入れることを確かめる","bool を数値の引数として拒否することを確かめる","負・NaN・無限大を neo 側の ValueError にすることを確かめる","必須キー（model_gb・vram_gb）が無い時に ValueError になることを確かめる","型が違う時（文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_vram_fit_check as wire


class TestWireVramFitCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: モデルが VRAM の 0.9 倍以下なら「ok」を含む result を返す
    def test_run_returns_ok_when_model_fits(self):
        result = wire.run({"model_gb": 4.0, "vram_gb": 8.0})
        self.assertEqual(result, {"result": "ok"})

    # 正常系: モデルが VRAM の 0.9 倍を超えると「VRAM に収まらない」を返す
    def test_run_returns_not_fit_when_model_exceeds(self):
        result = wire.run({"model_gb": 7.5, "vram_gb": 8.0})
        self.assertEqual(result, {"result": "VRAM に収まらない"})

    # 境界: 0.9 倍ちょうどは収まると判定する（neo の <= に合わせる）
    def test_run_boundary_exactly_point_nine_is_ok(self):
        result = wire.run({"model_gb": 7.2, "vram_gb": 8.0})
        self.assertEqual(result, {"result": "ok"})

    # 境界: 0.9 倍をわずかに超えると収まらないと判定する
    def test_run_boundary_just_over_point_nine_is_not_fit(self):
        result = wire.run({"model_gb": 7.21, "vram_gb": 8.0})
        self.assertEqual(result, {"result": "VRAM に収まらない"})

    # 受け入れ: float の引数に int を渡しても受け入れて判定する
    def test_run_accepts_int_for_float_slots(self):
        result = wire.run({"model_gb": 2, "vram_gb": 8})
        self.assertEqual(result, {"result": "ok"})

    # 範囲外: bool は数値の引数として拒否し、ValueError にする
    def test_run_rejects_bool_for_numeric_slots(self):
        for params in (
            {"model_gb": True, "vram_gb": 8.0},
            {"model_gb": 1.0, "vram_gb": False},
        ):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 範囲外: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"model_gb": -1.0, "vram_gb": 8.0})

    # 範囲外: NaN と無限大は neo 側の ValueError がそのまま出る
    def test_run_non_finite_value_raises_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"model_gb": bad, "vram_gb": 8.0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（model_gb）が無い時は ValueError にする
    def test_run_missing_model_gb_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"vram_gb": 8.0})

    # 必須キー（vram_gb）が無い時は ValueError にする
    def test_run_missing_vram_gb_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"model_gb": 4.0})

    # 型が違う時（文字列・None）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("4.0", None, [4.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"model_gb": bad, "vram_gb": 8.0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([4.0, 8.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda model_gb, vram_gb: 42):
            out = wire.run({"model_gb": 1.0, "vram_gb": 2.0})
        self.assertEqual(out, {"result": 42})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"model_gb": 7.5, "vram_gb": 8.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_vram_fit_check_op")


if __name__ == "__main__":
    unittest.main()
