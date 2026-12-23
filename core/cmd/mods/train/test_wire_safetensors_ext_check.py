# wire_safetensors_ext_check の試験（unittest）。正常系（.safetensors で終わる・終わらない）、境界（大文字の拡張子・拡張子だけの名前・空文字）、必須キー欠落、型違い（filename が str でない・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_safetensors_ext_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["拡張子が .safetensors で終わる時に ok が True で problems が空になることを確かめる","終わらない時に ok が False で問題が一件になることを確かめる","大文字の .SAFETENSORS は一致しないとして ok が False になることを確かめる","拡張子だけの名前は一致として扱うことを確かめる","必須キー（filename）が無い時に ValueError になることを確かめる","型が違う時（filename が str でない）に ValueError になることを確かめる","bool を渡した時も型違いとして ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると filename が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_safetensors_ext_check as wire


class TestWireSafetensorsExtCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 拡張子が .safetensors なら ok が True で problems は空
    def test_run_accepts_safetensors_extension(self):
        result = wire.run({"filename": "model.safetensors"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 拡張子が違えば ok が False で問題が一件になる
    def test_run_rejects_other_extension(self):
        result = wire.run({"filename": "model.bin"})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["拡張子は .safetensors にしてください"]},
        )

    # 境界: 大文字の拡張子は一致しないものとして扱う（大文字小文字を区別する）
    def test_run_is_case_sensitive(self):
        result = wire.run({"filename": "model.SAFETENSORS"})
        self.assertFalse(result["ok"])

    # 境界: 拡張子だけの名前も末尾が一致するので ok が True になる
    def test_run_accepts_bare_extension_name(self):
        result = wire.run({"filename": ".safetensors"})
        self.assertTrue(result["ok"])

    # 境界: 空文字は拡張子で終わらないので ok が False になる
    def test_run_rejects_empty_filename(self):
        result = wire.run({"filename": ""})
        self.assertFalse(result["ok"])

    # 境界: 拡張子を含むが末尾ではない名前は一致しない
    def test_run_rejects_extension_not_at_end(self):
        result = wire.run({"filename": "model.safetensors.bak"})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると filename が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（filename）が無い時は ValueError にする
    def test_run_missing_filename_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "model.safetensors"})

    # 型が違う時（filename が str でない）は ValueError にする
    def test_run_non_str_filename_raises_value_error(self):
        for bad in (1, 1.5, None, ["model.safetensors"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"filename": bad})

    # 型が違う時（bool）は str の型違いとして ValueError にする
    def test_run_bool_filename_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"filename": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["model.safetensors"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda filename: True):
            out = wire.run({"filename": "model.safetensors"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"filename": "model.bin"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_safetensors_ext_check_op")


if __name__ == "__main__":
    unittest.main()
