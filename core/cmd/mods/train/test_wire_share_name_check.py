# wire_share_name_check の試験（unittest）。正常系（形式が合う・合わない）、境界（長さ 1 と 80、81、末尾改行）、必須キー欠落、型違い（name が str でない、bool）、params の型違い（list・None）、省略時の挙動、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_share_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["形式が合う name で ok が True と problems の空一覧になることを確かめる","形式が合わない name で ok が False と一件の problems になることを確かめる","長さの境界（1 と 80 は ok、0 と 81 は ng）を確かめる","末尾改行を含む name は ng になることを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","name が str でない時（数・None・list・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時に空の dict として扱われ、ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_share_name_check as wire


class TestWireShareNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英数字と . _ - だけの name は ok が True で problems が空になる
    def test_run_accepts_valid_name(self):
        result = wire.run({"name": "model-v1.2_final"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 使えない文字（空白や日本語）を含む name は ok が False で一件の problems になる
    def test_run_rejects_invalid_characters(self):
        for bad in ("my model", "モデル", "a/b"):
            with self.subTest(bad=bad):
                result = wire.run({"name": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 境界: 長さ 1 の name は ok になる
    def test_run_accepts_length_one(self):
        self.assertTrue(wire.run({"name": "a"})["ok"])

    # 境界: 長さ 80 の name は ok になる
    def test_run_accepts_length_eighty(self):
        self.assertTrue(wire.run({"name": "a" * 80})["ok"])

    # 境界: 長さ 81 の name は ok が False になる
    def test_run_rejects_length_eighty_one(self):
        self.assertFalse(wire.run({"name": "a" * 81})["ok"])

    # 境界: 空文字の name は ok が False になる
    def test_run_rejects_empty_name(self):
        self.assertFalse(wire.run({"name": ""})["ok"])

    # 境界: 末尾に改行を含む name は fullmatch により ok が False になる
    def test_run_rejects_trailing_newline(self):
        self.assertFalse(wire.run({"name": "abc\n"})["ok"])

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "abc"})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], b"abc"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（bool）は str ではないので ValueError にする
    def test_run_bool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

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
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "abc"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "bad name"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_share_name_check_op")


if __name__ == "__main__":
    unittest.main()
