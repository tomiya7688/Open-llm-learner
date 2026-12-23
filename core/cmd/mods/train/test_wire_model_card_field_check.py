# wire_model_card_field_check の試験（unittest）。正常系（空でない項目）、範囲外（空白だけ・200字の境界・201字）、必須キー欠落、型違い、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_model_card_field_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な項目で ok が True と空の problems になることを確かめる","空の項目と空白だけの項目で ok が False になることを確かめる","200 字は通り 201 字は不正になることを確かめる","必須キー（field）が無い時に ValueError になることを確かめる","型が違う時（str でない）に ValueError になることを確かめる","params が省略・list・None の時の扱いを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_model_card_field_check as wire


class TestWireModelCardFieldCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空でない項目は ok が True、problems は空の一覧になる
    def test_run_returns_ok_for_valid_field(self):
        result = wire.run({"field": "Llama 系の小型モデル"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空の項目は ok が False で「項目が不正」を一件含む
    def test_run_empty_field_is_not_ok(self):
        result = wire.run({"field": ""})
        self.assertEqual(result, {"ok": False, "problems": ["項目が不正"]})

    # 範囲外: 空白だけの項目も空として扱い ok が False になる
    def test_run_whitespace_only_field_is_not_ok(self):
        for bad in (" ", "\t", "   \n  "):
            with self.subTest(bad=bad):
                result = wire.run({"field": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["項目が不正"])

    # 境界: 200 字ちょうどの項目は ok が True になる
    def test_run_200_chars_is_ok(self):
        result = wire.run({"field": "a" * 200})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 201 字の項目は ok が False になる
    def test_run_201_chars_is_not_ok(self):
        result = wire.run({"field": "a" * 201})
        self.assertEqual(result, {"ok": False, "problems": ["項目が不正"]})

    # 省略: params を省略すると空の dict とみなされ、field が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（field）が無い時は ValueError にする
    def test_run_missing_field_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "値"})

    # 型が違う時（field が str でない）は ValueError にする
    def test_run_non_str_field_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"field": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["モデル"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda field: True):
            out = wire.run({"field": "モデル"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"field": "  "}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_model_card_field_check_op")


if __name__ == "__main__":
    unittest.main()
