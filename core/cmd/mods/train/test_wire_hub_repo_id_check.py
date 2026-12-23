# wire_hub_repo_id_check の試験（unittest）。正常な owner/name、問題の種類（スラッシュ数・空・使えない文字・両方）、許される文字、必須キー欠落、型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_hub_repo_id_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい owner/name が ok True になることを確かめる","スラッシュの数が違う時に問題になることを確かめる","owner や name が空・使えない文字の時に問題の文が出ることを確かめる","許される文字（英数と -_.）が通ることを確かめる","必須キー（repo_id）が無い時に ValueError になることを確かめる","型が違う時（repo_id が str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_hub_repo_id_check as wire


class TestWireHubRepoIdCheck(unittest.TestCase):
    # {"責務":"run の正常系・問題の検出・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 正しい owner/name は ok が True で problems が空になる
    def test_run_accepts_valid_owner_name(self):
        result = wire.run({"repo_id": "octo/hello"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: スラッシュが無い時は ok が False になり、スラッシュの問題が一件出る
    def test_run_no_slash_reports_problem(self):
        result = wire.run({"repo_id": "octohello"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["スラッシュは 1 つだけ必要です"])

    # 範囲外: スラッシュが二つ以上の時は ok が False になる
    def test_run_two_slashes_reports_problem(self):
        result = wire.run({"repo_id": "a/b/c"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["スラッシュは 1 つだけ必要です"])

    # 境界: 空の文字列は、スラッシュが無い問題として ok が False になる
    def test_run_empty_string_reports_problem(self):
        result = wire.run({"repo_id": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: owner が空の時は owner の空の問題が出る
    def test_run_empty_owner_reports_problem(self):
        result = wire.run({"repo_id": "/name"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["owner が空です"])

    # 範囲外: name が空の時は name の空の問題が出る
    def test_run_empty_name_reports_problem(self):
        result = wire.run({"repo_id": "owner/"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["name が空です"])

    # 範囲外: owner に使えない文字がある時は owner の文字の問題が出る
    def test_run_invalid_char_in_owner_reports_problem(self):
        result = wire.run({"repo_id": "ow ner/name"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["owner に使えない文字があります"])

    # 範囲外: name に使えない文字がある時は name の文字の問題が出る
    def test_run_invalid_char_in_name_reports_problem(self):
        result = wire.run({"repo_id": "owner/na#me"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["name に使えない文字があります"])

    # 範囲外: owner と name の両方に問題がある時は、owner・name の順に二件出る
    def test_run_both_parts_invalid_reports_two_problems_in_order(self):
        result = wire.run({"repo_id": "o w/n*m"})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["owner に使えない文字があります", "name に使えない文字があります"],
        )

    # 境界: 英数と - _ . の組み合わせは許され、ok が True になる
    def test_run_allows_dash_underscore_dot(self):
        result = wire.run({"repo_id": "my-org.x_y/repo.name-1"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 必須キー（repo_id）が無い時は ValueError にする
    def test_run_missing_repo_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "octo/hello"})

    # 省略: params を省略すると空の dict とみなされ、repo_id が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（repo_id が str でない）は ValueError にする
    def test_run_non_str_repo_id_raises_value_error(self):
        for bad in (None, 1, ["octo/hello"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"repo_id": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["octo/hello"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda repo_id: True):
            out = wire.run({"repo_id": "octo/hello"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"repo_id": "o w/n*m"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_hub_repo_id_check_op")


if __name__ == "__main__":
    unittest.main()
