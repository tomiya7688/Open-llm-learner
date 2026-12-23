# wire_mime_image_check の試験（unittest）。対応済みの種別（png・jpeg・webp）の正常系、未対応の種別、大文字小文字や空文字の境界、必須キー欠落、型違い（mime が str でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_mime_image_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応済みの種別（png・jpeg・webp）で ok が True と問題の空の一覧になることを確かめる","未対応の種別で ok が False と一件の問題になることを確かめる","大文字小文字の違いや空文字は完全一致しないので未対応になることを確かめる","必須キー（mime）が無い時と params を省略した時に ValueError になることを確かめる","型が違う時（mime が str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_mime_image_check as wire


class TestWireMimeImageCheck(unittest.TestCase):
    # {"責務":"run の正常系・未対応・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 対応済みの png は ok が True で問題の一覧が空になる
    def test_run_png_is_ok(self):
        result = wire.run({"mime": "image/png"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 対応済みの jpeg は ok が True になる
    def test_run_jpeg_is_ok(self):
        result = wire.run({"mime": "image/jpeg"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 対応済みの webp は ok が True になる
    def test_run_webp_is_ok(self):
        result = wire.run({"mime": "image/webp"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未対応の種別（gif）は ok が False で問題が一件になる
    def test_run_unsupported_type_lists_one_problem(self):
        result = wire.run({"mime": "image/gif"})
        self.assertEqual(result, {"ok": False, "problems": ["画像の種別が未対応"]})

    # 境界: 大文字小文字が違う種別は完全一致しないので未対応になる
    def test_run_is_case_sensitive(self):
        for bad in ("IMAGE/PNG", "image/PNG", "Image/Jpeg"):
            with self.subTest(bad=bad):
                result = wire.run({"mime": bad})
                self.assertFalse(result["ok"])

    # 境界: 空文字や前後に空白がある種別も未対応になる
    def test_run_empty_or_padded_type_is_unsupported(self):
        for bad in ("", " image/png", "image/png "):
            with self.subTest(bad=bad):
                result = wire.run({"mime": bad})
                self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、mime が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（mime）が無い時は ValueError にする
    def test_run_missing_mime_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "image/png"})

    # 型が違う時（mime が str でない）は ValueError にする
    def test_run_non_str_mime_raises_value_error(self):
        for bad in (1, 1.5, None, ["image/png"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"mime": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["image/png"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（対象の関数を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda mime: True):
            out = wire.run({"mime": "image/png"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"mime": "image/gif"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_mime_image_check_op")


if __name__ == "__main__":
    unittest.main()
