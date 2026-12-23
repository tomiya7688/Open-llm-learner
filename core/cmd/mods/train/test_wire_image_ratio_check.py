# wire_image_ratio_check の試験（unittest）。正常系（範囲内・境界値）、範囲外、寸法が 1 未満、必須キー欠落、型違い（bool・文字列・float の寸法）、int の float 受け入れ、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_image_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["縦横比が範囲内の時に ok が True になることを確かめる","境界値（幅÷高さが 0.25 と 4.0）で ok が True になることを確かめる","範囲外の時に ok が False と問題の一覧になることを確かめる","寸法が 1 未満の時に neo 側の ValueError になることを確かめる","必須キー（width・height）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None・float）に ValueError になることを確かめる","int を float 型の引数に渡せることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_image_ratio_check as wire


class TestWireImageRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 正方形の画像は範囲内なので ok が True で問題の一覧は空になる
    def test_run_square_is_ok(self):
        result = wire.run({"width": 100, "height": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 幅÷高さがちょうど 4.0 の時は範囲内（ok が True）になる
    def test_run_upper_boundary_is_ok(self):
        result = wire.run({"width": 400, "height": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 幅÷高さがちょうど 0.25 の時は範囲内（ok が True）になる
    def test_run_lower_boundary_is_ok(self):
        result = wire.run({"width": 100, "height": 400})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 幅が高さの 4 倍を超えると ok が False になり、問題の説明が一件入る
    def test_run_too_wide_is_not_ok(self):
        result = wire.run({"width": 401, "height": 100})
        self.assertEqual(result, {"ok": False, "problems": ["縦横比が範囲外"]})

    # 範囲外: 高さが幅の 4 倍を超えると ok が False になる
    def test_run_too_tall_is_not_ok(self):
        result = wire.run({"width": 100, "height": 401})
        self.assertEqual(result, {"ok": False, "problems": ["縦横比が範囲外"]})

    # 寸法が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_zero_dimension_raises_value_error(self):
        for params in ({"width": 0, "height": 10}, {"width": 10, "height": -1}):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 省略: params を省略すると空の dict とみなされ、width が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（width）が無い時は ValueError にする
    def test_run_missing_width_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"height": 10})

    # 必須キー（height）が無い時は ValueError にする
    def test_run_missing_height_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": 10})

    # 型が違う時（bool・文字列・None・float の寸法）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        bad_values = (True, False, "10", None, 10.5)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"width": bad, "height": 10})
                with self.assertRaises(ValueError):
                    wire.run({"width": 10, "height": bad})

    # float の引数（型ヒントが float の時）には int を受け入れる
    def test_build_kwargs_accepts_int_for_float_slot(self):
        def target(ratio: float) -> dict:
            return {}

        with mock.patch.object(wire, "_TARGET", target):
            kwargs = wire._build_kwargs({"ratio": 3})
        self.assertEqual(kwargs, {"ratio": 3})

    # float の引数に bool を渡した時は型違いとして ValueError にする
    def test_build_kwargs_rejects_bool_for_float_slot(self):
        def target(ratio: float) -> dict:
            return {}

        with mock.patch.object(wire, "_TARGET", target):
            with self.assertRaises(ValueError):
                wire._build_kwargs({"ratio": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10, 10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda width, height: True):
            out = wire.run({"width": 10, "height": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"width": 401, "height": 100}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_image_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
