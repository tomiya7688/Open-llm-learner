# wire_resume_compat_check の試験（unittest）。一致（ok）・不一致（構造が違う）の正常系、必須キー欠落、型違い（str でない値）、params の型違い（list・None）、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_resume_compat_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["印が一致する時に ok が True と空の problems になることを確かめる","印が違う時に ok が False と問題の一覧になることを確かめる","params を省略すると必須キー不足で ValueError になることを確かめる","必須キー（saved_signature・current_signature）が無い時に ValueError になることを確かめる","値が str でない時（None・int・list など）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_resume_compat_check as wire


class TestWireResumeCompatCheck(unittest.TestCase):
    # {"責務":"run の正常系・異常系・OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 印が一致すれば ok が True で problems は空になる
    def test_run_same_signature_is_ok(self):
        result = wire.run({"saved_signature": "abc", "current_signature": "abc"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 印が違えば ok が False で「構造が違うため再開できない」を一件含む
    def test_run_different_signature_is_not_ok(self):
        result = wire.run({"saved_signature": "abc", "current_signature": "abd"})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["構造が違うため再開できない"]},
        )

    # 境界: 空文字同士は一致として扱われる
    def test_run_two_empty_strings_is_ok(self):
        result = wire.run({"saved_signature": "", "current_signature": ""})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 大文字と小文字だけが違う印は一致しないものとして扱う
    def test_run_case_difference_is_not_ok(self):
        result = wire.run({"saved_signature": "Abc", "current_signature": "abc"})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（saved_signature）が無い時は ValueError にする
    def test_run_missing_saved_signature_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"current_signature": "abc"})

    # 必須キー（current_signature）が無い時は ValueError にする
    def test_run_missing_current_signature_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"saved_signature": "abc"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_non_str_value_raises_value_error(self):
        for bad in (None, 1, 1.5, ["a"], b"abc"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"saved_signature": bad, "current_signature": "abc"})

    # 型が違う時（current_signature が str でない）は ValueError にする
    def test_run_non_str_current_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"saved_signature": "abc", "current_signature": 3})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["abc", "abc"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(
            wire, "_TARGET", lambda saved_signature, current_signature: True
        ):
            out = wire.run({"saved_signature": "a", "current_signature": "a"})
        self.assertEqual(out, {"result": True})

    # 余分なキーは関数へ渡されず、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run(
            {"saved_signature": "abc", "current_signature": "abc", "extra": 1}
        )
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"saved_signature": "abc", "current_signature": "abd"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_resume_compat_check_op")


if __name__ == "__main__":
    unittest.main()
