# wire_data_source_kind_check の試験（unittest）。許可された種別での ok、許可されない値での problems、大文字小文字の違い、空文字、必須キー欠落、型違い（str 以外）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_source_kind_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可された各種別で ok が True になることを確かめる","許可されない値で ok が False と問題の一覧になることを確かめる","空文字と大文字の種別が不正になることを確かめる","kind が無い時に ValueError になることを確かめる","kind が str 以外の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると kind が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_source_kind_check as wire


class TestWireDataSourceKindCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許可された種別は ok が True で problems が空になる
    def test_run_allowed_kinds_are_ok(self):
        for kind in ("manual", "import", "generated", "shared"):
            with self.subTest(kind=kind):
                self.assertEqual(
                    wire.run({"kind": kind}), {"ok": True, "problems": []}
                )

    # 範囲外: 許可されない種別は ok が False で問題が一件の一覧になる
    def test_run_unknown_kind_lists_problem(self):
        result = wire.run({"kind": "scraped"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["出どころ種別が不正です: scraped"])

    # 境界: 空文字は許可されない種別として問題になる
    def test_run_empty_string_is_problem(self):
        result = wire.run({"kind": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 大文字の種別は許可されない（大文字小文字を区別する）
    def test_run_uppercase_kind_is_problem(self):
        result = wire.run({"kind": "MANUAL"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["出どころ種別が不正です: MANUAL"])

    # 境界: 余分なキーがあっても kind だけを使い、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"kind": "import", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、kind が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（kind）が無い時は ValueError にする
    def test_run_missing_kind_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "manual"})

    # 型が違う時（kind が str でない）は ValueError にする
    def test_run_non_str_kind_raises_value_error(self):
        for bad in (1, 1.5, None, ["manual"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"kind": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["manual"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda kind: True):
            out = wire.run({"kind": "manual"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"kind": "scraped"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_source_kind_check_op")


if __name__ == "__main__":
    unittest.main()
