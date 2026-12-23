# wire_train_resume_state_check の試験（unittest）。正常系（fresh・resumed・finished）、定義外の状態、空文字、省略・必須キー欠落、型違い（None・int・list）、bool の扱い、params の型違い、非 dict の結果の包み、params が変更されないこと、宣言表の値、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_resume_state_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["定義された状態が ok になることを確かめる","定義にない状態・空文字が問題として一件ずつ記録されることを確かめる","params の省略・必須キー欠落が ValueError になることを確かめる","state の型違いが ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","宣言表と OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_train_resume_state_check as wire


class TestWireTrainResumeStateCheck(unittest.TestCase):
    # {"責務":"run の正常系・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: fresh は定義の中にあるので ok が True で問題の一覧は空になる
    def test_run_accepts_fresh(self):
        result = wire.run({"state": "fresh"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: resumed は定義の中にあるので ok が True になる
    def test_run_accepts_resumed(self):
        result = wire.run({"state": "resumed"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: finished は定義の中にあるので ok が True になる
    def test_run_accepts_finished(self):
        result = wire.run({"state": "finished"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 定義にない状態は ok が False で、問題が一件記録される
    def test_run_rejects_unknown_state(self):
        result = wire.run({"state": "paused"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 空文字は定義にないので問題として記録される
    def test_run_rejects_empty_string(self):
        result = wire.run({"state": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 大文字小文字は区別され、Fresh は定義にないので問題になる
    def test_run_is_case_sensitive(self):
        result = wire.run({"state": "Fresh"})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、state が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（state）が無い時は ValueError にする
    def test_run_missing_state_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "fresh"})

    # 型が違う時（state が str でない）は ValueError にする（宣言表の型で検査する）
    def test_run_non_str_state_raises_value_error(self):
        for bad in (1, None, ["fresh"], b"fresh"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"state": bad})

    # 型違い: bool は str の型としても扱わず、ValueError にする
    def test_run_bool_state_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"state": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["fresh"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda state: True):
            out = wire.run({"state": "fresh"})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、state だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"state": "resumed", "extra": 123})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"state": "paused"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 宣言表の値: neo 側に型ヒントが無い state は str として宣言されている
    def test_declared_types_for_state(self):
        self.assertIs(wire._DECLARED_TYPES["state"], str)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_resume_state_check_op")


if __name__ == "__main__":
    unittest.main()
