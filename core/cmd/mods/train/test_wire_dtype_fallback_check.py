# wire_dtype_fallback_check の試験（unittest）。正常系（fp32・bf16 と cpu、fp16 と cuda）、問題あり（cpu で fp16）、範囲外の型名（fp8）、必須キー欠落（dtype・device）、型違い（dtype・device が str でない）、params の型違い（list・None）、省略時の挙動、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_dtype_fallback_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["fp32 や bf16 を cpu で渡した時に ok が True と problems が空になることを確かめる","cpu で fp16 を渡した時に問題が一件の problems になることを確かめる","cuda で fp16 を渡した時は問題が無いことを確かめる","範囲外の型名（fp8）の時に neo 側の ValueError になることを確かめる","必須キー（dtype・device）が無い時に ValueError になることを確かめる","型が違う時（dtype・device が str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params の省略は必須キー欠落の ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_dtype_fallback_check as wire


class TestWireDtypeFallbackCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: fp32 を cpu で渡すと、ok が True で problems が空になる
    def test_run_fp32_on_cpu_is_ok(self):
        result = wire.run({"dtype": "fp32", "device": "cpu"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: bf16 を cpu で渡すと、ok が True で problems が空になる
    def test_run_bf16_on_cpu_is_ok(self):
        result = wire.run({"dtype": "bf16", "device": "cpu"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: fp16 を cuda で渡すと、CPU の問題にならず ok が True になる
    def test_run_fp16_on_cuda_is_ok(self):
        result = wire.run({"dtype": "fp16", "device": "cuda"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 問題あり: fp16 を cpu で渡すと、「CPU では fp16 を避ける」の一件の problems になる
    def test_run_fp16_on_cpu_reports_one_problem(self):
        result = wire.run({"dtype": "fp16", "device": "cpu"})
        self.assertEqual(result, {"ok": False, "problems": ["CPU では fp16 を避ける"]})

    # 境界: 余分なキーがあっても、関数の引数に無いものは無視され結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"dtype": "fp32", "device": "cpu", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 型の名前が fp32・fp16・bf16 以外（fp8）なら neo 側の ValueError になる
    def test_run_unknown_dtype_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"dtype": "fp8", "device": "cpu"})

    # 省略: params を省略すると空の dict とみなされ、dtype が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（dtype）が無い時は ValueError にする
    def test_run_missing_dtype_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"device": "cpu"})

    # 必須キー（device）が無い時は ValueError にする
    def test_run_missing_device_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"dtype": "fp32"})

    # 型が違う時（dtype・device が str でない）は ValueError にする
    def test_run_non_str_values_raise_value_error(self):
        for bad in (1, 1.5, None, ["fp32"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"dtype": bad, "device": "cpu"})
                with self.assertRaises(ValueError):
                    wire.run({"dtype": "fp32", "device": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"dtype": "fp32", "device": "cpu"}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda dtype, device: True):
            out = wire.run({"dtype": "fp32", "device": "cpu"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"dtype": "fp16", "device": "cpu"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_dtype_fallback_check_op")


if __name__ == "__main__":
    unittest.main()
