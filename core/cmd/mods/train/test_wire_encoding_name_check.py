# wire_encoding_name_check の試験（unittest）。許可された名前（大文字小文字・4種）、未対応・空・前後の空白、必須キー欠落、型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_encoding_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可された名前（utf-8・utf-8-sig・shift_jis・cp932）が ok になることを確かめる","大文字小文字の違いだけは同じ名前として ok になることを確かめる","未対応の名前は ok が False で問題の一覧に入ることを確かめる","空文字は空の問題として扱われることを確かめる","前後の空白は補正されず未対応になることを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","型が違う時（name が str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_encoding_name_check as wire


class TestWireEncodingNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・未対応・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許可された4種のいずれも ok が True で問題が空になる
    def test_run_accepts_each_allowed_encoding(self):
        for name in ("utf-8", "utf-8-sig", "shift_jis", "cp932"):
            with self.subTest(name=name):
                result = wire.run({"name": name})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 大文字小文字の違いだけは同じ名前として ok になる
    def test_run_accepts_case_insensitive_name(self):
        result = wire.run({"name": "UTF-8"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 許可されていない名前は ok が False になり、元の綴りを含む問題が一件入る
    def test_run_unsupported_name_lists_one_problem(self):
        result = wire.run({"name": "latin-1"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("latin-1", result["problems"][0])

    # 境界: 空文字は ok が False で、名前が空だという問題になる
    def test_run_empty_name_reports_empty_problem(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": False, "problems": ["エンコーディング名が空です"]})

    # 境界: 前後の空白は補正されず、未対応として扱われる
    def test_run_whitespace_is_not_stripped(self):
        result = wire.run({"name": " utf-8"})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "utf-8"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, None, ["utf-8"], b"utf-8", True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["utf-8"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 余分なキーは無視され、name だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"name": "cp932", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（encoding_name_check の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "utf-8"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "Shift_JIS"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_encoding_name_check_op")


if __name__ == "__main__":
    unittest.main()
