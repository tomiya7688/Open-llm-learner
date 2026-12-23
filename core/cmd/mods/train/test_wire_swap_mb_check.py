# wire_swap_mb_check の試験（unittest）。正常系（0・通常・桁区切り）、負の値（ok=False）、型違い（float・bool・str・None）、必須キー欠落、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_swap_mb_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正の値で ok が True と表示文字列になることを確かめる","0 が有効な値として扱われることを確かめる","1000 以上が桁区切りになることを確かめる","負の値で ok が False と problems が入り text が空になることを確かめる","float・bool・str・None の型違いで ValueError になることを確かめる","必須キー（swap_mb）が無い時、省略時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_swap_mb_check as wire


class TestWireSwapMbCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 通常の値は ok が True で「スワップ 512 MB」の text を返す
    def test_run_returns_text_when_valid(self):
        result = wire.run({"swap_mb": 512})
        self.assertEqual(result, {"ok": True, "problems": [], "text": "スワップ 512 MB"})

    # 境界: 0 は有効な「スワップ 0 MB」として扱う
    def test_run_zero_is_valid(self):
        result = wire.run({"swap_mb": 0})
        self.assertEqual(result, {"ok": True, "problems": [], "text": "スワップ 0 MB"})

    # 正常系: 1000 以上は 3 桁区切りで表示する
    def test_run_formats_thousands_separator(self):
        result = wire.run({"swap_mb": 1234})
        self.assertEqual(result["text"], "スワップ 1,234 MB")
        self.assertTrue(result["ok"])

    # 範囲外: 負の値は ok が False、problems が一件、text が空になる
    def test_run_negative_is_problem(self):
        result = wire.run({"swap_mb": -1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["text"], "")

    # 型違い: float は ValueError にする（neo 側の TypeError より前に止める）
    def test_run_float_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"swap_mb": 1.5})

    # 型違い: bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"swap_mb": bad})

    # 型違い: 文字列や None は ValueError にする
    def test_run_str_and_none_raise_value_error(self):
        for bad in ("512", None, [512]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"swap_mb": bad})

    # 必須キー（swap_mb）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 省略: params を省略すると空の dict とみなされ、swap_mb が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([512])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 関数の戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda swap_mb: "表示"):
            out = wire.run({"swap_mb": 1})
        self.assertEqual(out, {"result": "表示"})

    # 余分なキーは無視され、neo 側の結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"swap_mb": 64, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": [], "text": "スワップ 64 MB"})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"swap_mb": -5, "extra": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_swap_mb_check_op")


if __name__ == "__main__":
    unittest.main()
