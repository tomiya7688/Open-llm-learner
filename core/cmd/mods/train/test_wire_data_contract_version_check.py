# wire_data_contract_version_check の試験（unittest）。正常系（形が正しい版・形が不正な版）、境界（空文字・前後の空白・改行・桁の多い版）、必須キー欠落、型違い（str でない値・bool）、params の型違い（list・None）、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_contract_version_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["形が正しい版（1.0）で ok が True になることを確かめる","形が不正な版で ok が False と問題の一覧になることを確かめる","空文字・前後の空白・改行を含む版が不正として扱われることを確かめる","桁の多い版（10.20）が正しい形として扱われることを確かめる","version が無い時に ValueError になることを確かめる","version が str でない時（bool・int・None・list）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時に ValueError になることを確かめる","neo の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_contract_version_check as wire


class TestWireDataContractVersionCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 「数字.数字」の形の版（1.0）は ok が True で問題が空になる
    def test_run_accepts_valid_version(self):
        result = wire.run({"version": "1.0"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 形が不正な版（v1.0）は ok が False で、理由が problems に入る
    def test_run_rejects_version_with_prefix(self):
        result = wire.run({"version": "v1.0"})
        self.assertEqual(result, {"ok": False, "problems": ["契約の版が不正"]})

    # 境界: 空文字は形に合わないので ok が False になる
    def test_run_rejects_empty_string(self):
        result = wire.run({"version": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["契約の版が不正"])

    # 境界: 前後に空白や改行があると完全一致しないので ok が False になる
    def test_run_rejects_whitespace_and_newline(self):
        for bad in (" 1.0", "1.0 ", "1.0\n", "1\n.0"):
            with self.subTest(bad=bad):
                result = wire.run({"version": bad})
                self.assertFalse(result["ok"])

    # 境界: 桁が多い版（10.20）は数字の並びとして正しいので ok が True になる
    def test_run_accepts_multi_digit_version(self):
        result = wire.run({"version": "10.20"})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 範囲外: 数字が無い、ピリオドが無い、3 段の版は ok が False になる
    def test_run_rejects_other_shapes(self):
        for bad in ("1", "1.0.0", "a.b", "1..0"):
            with self.subTest(bad=bad):
                result = wire.run({"version": bad})
                self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、version が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（version）が無い時は ValueError にする
    def test_run_missing_version_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "1.0"})

    # 型が違う時（str でない）は ValueError にする
    def test_run_non_str_version_raises_value_error(self):
        for bad in (1, 1.0, None, ["1.0"], b"1.0"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"version": bad})

    # 型が違う時（bool）は str の型違いとして ValueError にする
    def test_run_bool_version_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"version": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["1.0"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda version: True):
            out = wire.run({"version": "1.0"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"version": "v1.0"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_contract_version_check_op")


if __name__ == "__main__":
    unittest.main()
