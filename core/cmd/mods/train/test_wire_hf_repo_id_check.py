# wire_hf_repo_id_check の試験（unittest）。正常系（形が正しい ID・区切りや記号の許容）、範囲外（区切りの過不足・空の部分・不許可の文字）、省略、必須キー欠落、型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_hf_repo_id_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["形が正しい ID で ok が True・problems が空になることを確かめる","記号（ハイフン・アンダースコア・ドット）を含む ID が通ることを確かめる","区切りの / が無い・多い時に ok が False になることを確かめる","所有者か名前が空の時に ok が False になることを確かめる","許可されない文字を含む時に ok が False になることを確かめる","params を省略すると repo_id が無いので ValueError になることを確かめる","必須キー（repo_id）が無い時に ValueError になることを確かめる","型が違う時（str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_hf_repo_id_check as wire


class TestWireHfRepoIdCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 所有者/名前の形が正しければ ok が True・problems が空の dict を返す
    def test_run_accepts_valid_repo_id(self):
        result = wire.run({"repo_id": "owner/name"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: ハイフン・アンダースコア・ドットを含む ID も通る
    def test_run_accepts_hyphen_underscore_dot(self):
        result = wire.run({"repo_id": "my-org_1/model.v2"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 区切りの / が無いと ok が False で問題が一件入る
    def test_run_without_slash_is_not_ok(self):
        result = wire.run({"repo_id": "ownername"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 区切りの / が二つ以上あると ok が False になる
    def test_run_with_extra_slash_is_not_ok(self):
        result = wire.run({"repo_id": "a/b/c"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 所有者または名前が空だと ok が False になる
    def test_run_with_empty_part_is_not_ok(self):
        for bad in ("/name", "owner/", "/"):
            with self.subTest(bad=bad):
                result = wire.run({"repo_id": bad})
                self.assertFalse(result["ok"])

    # 範囲外: 許可されない文字（空白・日本語・記号）を含むと ok が False になる
    def test_run_with_disallowed_char_is_not_ok(self):
        for bad in ("own er/name", "owner/名前", "owner/na#me", "owner/na me"):
            with self.subTest(bad=bad):
                result = wire.run({"repo_id": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["リポジトリ ID の形式が違う"])

    # 境界: 空文字は ok が False になる（部分が一字も無いため）
    def test_run_empty_string_is_not_ok(self):
        result = wire.run({"repo_id": ""})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、repo_id が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（repo_id）が無い時は ValueError にする
    def test_run_missing_repo_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "owner/name"})

    # 型が違う時（str でない）は ValueError にする
    def test_run_non_str_repo_id_raises_value_error(self):
        for bad in (1, None, ["owner/name"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"repo_id": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["owner/name"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda repo_id: True):
            out = wire.run({"repo_id": "owner/name"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"repo_id": "bad id"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_hf_repo_id_check_op")


if __name__ == "__main__":
    unittest.main()
