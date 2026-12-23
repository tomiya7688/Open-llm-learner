# wire_image_ext_check の試験（unittest）。許可された拡張子（大文字・先頭の「.」・前後の空白を含む）、許可外・空・二重のドット、省略と必須キー欠落、型違い（None・数値・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_image_ext_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可された拡張子が ok True と正規化された ext になることを確かめる","先頭の「.」と前後の空白が除かれることを確かめる","許可外・空文字・「..png」が ok False と空の ext になることを確かめる","params を省略すると ext が無いので ValueError になることを確かめる","必須キー（ext）が無い時に ValueError になることを確かめる","型が違う時（None・数値・bool・リスト）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_image_ext_check as wire


class TestWireImageExtCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許可された拡張子は ok が True で、小文字に正規化された ext を返す
    def test_run_accepts_allowed_ext(self):
        result = wire.run({"ext": "png"})
        self.assertEqual(result, {"ok": True, "problems": [], "ext": "png"})

    # 境界: 大文字の拡張子は小文字にそろえて受け付ける
    def test_run_accepts_uppercase_ext(self):
        result = wire.run({"ext": "JPEG"})
        self.assertEqual(result, {"ok": True, "problems": [], "ext": "jpeg"})

    # 境界: 先頭の「.」は有っても無くても同じ結果になる
    def test_run_strips_single_leading_dot(self):
        result = wire.run({"ext": ".webp"})
        self.assertEqual(result, {"ok": True, "problems": [], "ext": "webp"})

    # 境界: 前後の空白は除かれてから判定される
    def test_run_strips_surrounding_spaces(self):
        result = wire.run({"ext": "  jpg  "})
        self.assertEqual(result, {"ok": True, "problems": [], "ext": "jpg"})

    # 範囲外: 許可外の拡張子は ok が False・ext が空・problems が 1 件になる
    def test_run_rejects_unknown_ext(self):
        result = wire.run({"ext": "gif"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["ext"], "")
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 空文字は許可外として ok が False になる（ValueError にはしない）
    def test_run_empty_ext_is_not_ok(self):
        result = wire.run({"ext": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["ext"], "")

    # 範囲外: 先頭の「.」が 2 つ以上なら不正として ok が False になる
    def test_run_double_dot_is_not_ok(self):
        result = wire.run({"ext": "..png"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["ext"], "")

    # 省略: params を省略すると空の dict とみなされ、ext が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（ext）が無い時は ValueError にする
    def test_run_missing_ext_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "png"})

    # 型が違う時（ext が str でない）は ValueError にする
    def test_run_non_str_ext_raises_value_error(self):
        for bad in (None, 1, 1.5, ["png"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ext": bad})

    # 型が違う時（ext が bool）は ValueError にする
    def test_run_bool_ext_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ext": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["png"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda ext: ["x"]):
            out = wire.run({"ext": "png"})
        self.assertEqual(out, {"result": ["x"]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"ext": ".PNG"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_image_ext_check_op")


if __name__ == "__main__":
    unittest.main()
