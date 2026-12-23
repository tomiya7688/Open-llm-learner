# wire_grad_clip_check の試験（unittest）。正常系（int・float の受け入れ、0 のクリップなし注記）、範囲外（負・NaN・無限大は problems に入る）、必須キー欠落、型違い（str・bool・None）、params の型違い（list・None）、省略時の挙動、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_grad_clip_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["int を float 枠で受け入れ、注記に反映されることを確かめる","0 が「クリップなし」の注記になることを確かめる","正の float の注記が :g 形式になることを確かめる","負・NaN・無限大が ok False の problems になることを確かめる","必須キー（max_norm）が無い時に ValueError になることを確かめる","型が違う時（str・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると max_norm の欠落として ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_grad_clip_check as wire


class TestWireGradClipCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 正の float なら「勾配ノルムを 1.5 で切る」の注記と ok True を返す
    def test_run_positive_float_returns_clip_note(self):
        result = wire.run({"max_norm": 1.5})
        self.assertEqual(result, {"ok": True, "problems": [], "note": "勾配ノルムを 1.5 で切る"})

    # 正常系: int は float の枠で受け入れ、:g 形式で注記に入る（2 は「2」）
    def test_run_int_accepted_for_float_slot(self):
        result = wire.run({"max_norm": 2})
        self.assertEqual(result, {"ok": True, "problems": [], "note": "勾配ノルムを 2 で切る"})

    # 境界: 0 はクリップしないことを表し、注記は「クリップなし」になる
    def test_run_zero_means_no_clip(self):
        result = wire.run({"max_norm": 0})
        self.assertEqual(result, {"ok": True, "problems": [], "note": "クリップなし"})

    # 境界: 0.0 の float も「クリップなし」になる
    def test_run_zero_float_means_no_clip(self):
        result = wire.run({"max_norm": 0.0})
        self.assertEqual(result["note"], "クリップなし")
        self.assertTrue(result["ok"])

    # 注記: :g の書式で桁の余分な 0 が落ちる（1.0 は「1」）
    def test_run_note_drops_trailing_zeros(self):
        result = wire.run({"max_norm": 1.0})
        self.assertEqual(result["note"], "勾配ノルムを 1 で切る")

    # 範囲外: 負の値は ok False になり、problems に 0 以上の指摘が入り、note は空になる
    def test_run_negative_value_reports_problem(self):
        result = wire.run({"max_norm": -1.0})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["勾配クリップの値は 0 以上で指定してください"])
        self.assertEqual(result["note"], "")

    # 範囲外: NaN は ok False の有限性の指摘になる
    def test_run_nan_reports_problem(self):
        result = wire.run({"max_norm": float("nan")})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["勾配クリップの値は有限な数で指定してください"])
        self.assertEqual(result["note"], "")

    # 範囲外: 無限大も ok False の有限性の指摘になる
    def test_run_infinity_reports_problem(self):
        result = wire.run({"max_norm": float("inf")})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["勾配クリップの値は有限な数で指定してください"])

    # 省略: params を省略すると空の dict とみなされ、max_norm の欠落で ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（max_norm）が無い時は ValueError にする（余分なキーがあっても同じ）
    def test_run_missing_max_norm_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 型違い: 数値でない値（文字列・None・リスト）は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("1.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"max_norm": bad})

    # 型違い: bool は数値として扱わず ValueError にする（True と False の両方）
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"max_norm": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"max_norm": 1.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda max_norm: 5):
            out = wire.run({"max_norm": 1.0})
        self.assertEqual(out, {"result": 5})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"max_norm": -2.0, "extra": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_grad_clip_check_op")


if __name__ == "__main__":
    unittest.main()
