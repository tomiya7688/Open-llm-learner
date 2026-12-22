# wire_export_name_check の試験（unittest）。正常系（形式に合う名前）、範囲外（形式違い・長さ違い・改行付き）、必須キー欠落、型違い（name が str でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_export_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["形式に合う名前で ok が True と空の problems になることを確かめる","形式に合わない名前で ok が False と問題の一件になることを確かめる","長さの境界（1 文字・64 文字・65 文字）を確かめる","末尾の改行を含む名前が形式違いになることを確かめる","name が無い時に ValueError になることを確かめる","name が str でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_export_name_check as wire


class TestWireExportNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英小文字・数字・_・- だけの名前は ok が True で problems が空になる
    def test_run_accepts_valid_name(self):
        result = wire.run({"name": "abc_1-x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 英大文字を含む名前は ok が False で、問題が一件になる
    def test_run_rejects_uppercase(self):
        result = wire.run({"name": "Abc"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 空文字は長さ 1 未満なので ok が False になる
    def test_run_rejects_empty_string(self):
        result = wire.run({"name": ""})
        self.assertFalse(result["ok"])

    # 境界: 1 文字と 64 文字は ok が True になる
    def test_run_length_lower_and_upper_bounds_accepted(self):
        for name in ("a", "a" * 64):
            with self.subTest(length=len(name)):
                self.assertTrue(wire.run({"name": name})["ok"])

    # 境界: 65 文字は長さ違いで ok が False になる
    def test_run_rejects_65_characters(self):
        result = wire.run({"name": "a" * 65})
        self.assertFalse(result["ok"])

    # 範囲外: 末尾の改行を含む名前は全体一致しないので ok が False になる
    def test_run_rejects_trailing_newline(self):
        result = wire.run({"name": "abc\n"})
        self.assertFalse(result["ok"])

    # 範囲外: 空白や記号を含む名前は ok が False になる
    def test_run_rejects_space_and_symbols(self):
        for bad in ("a b", "a.b", "日本語"):
            with self.subTest(bad=bad):
                self.assertFalse(wire.run({"name": bad})["ok"])

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "abc"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["abc"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["abc"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: ["x"]):
            out = wire.run({"name": "abc"})
        self.assertEqual(out, {"result": ["x"]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "Bad Name"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_export_name_check_op")


if __name__ == "__main__":
    unittest.main()
