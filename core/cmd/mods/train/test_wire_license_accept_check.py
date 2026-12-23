# wire_license_accept_check の試験（unittest）。同意済み・未同意の正常系、省略と非 dict の params、必須キー欠落、型違い（bool 以外・bool の代わりの 1 や文字列）、追加キーの無視、neo の呼び出し引数、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_license_accept_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["同意済み（accepted が True）の時に ok が True で problems が空になることを確かめる","未同意（accepted が False）の時に ok が False で問題が一件になることを確かめる","params を省略すると accepted が無い扱いで ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","必須キー（accepted）が無い時に ValueError になることを確かめる","型が違う時（1、文字列、None）に ValueError になることを確かめる","追加のキーは無視されることを確かめる","neo に accepted が渡されることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_license_accept_check as wire


class TestWireLicenseAcceptCheck(unittest.TestCase):
    # {"責務":"run の正常系・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 同意済み（True）なら ok が True で problems が空の dict を返す
    def test_run_accepted_returns_ok(self):
        result = wire.run({"accepted": True})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未同意（False）なら ok が False で「利用条件への同意が必要」の一件を返す
    def test_run_not_accepted_returns_problem(self):
        result = wire.run({"accepted": False})
        self.assertEqual(result, {"ok": False, "problems": ["利用条件への同意が必要"]})

    # 省略: params を省略すると空の dict とみなされ、accepted が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（accepted）が無い時は ValueError にする
    def test_run_missing_accepted_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": True})

    # 型が違う時（bool でない）は ValueError にする。1 や文字列を同意とはみなさない
    def test_run_non_bool_raises_value_error(self):
        for bad in (1, 0, "yes", "true", None, 1.0):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"accepted": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"accepted": True}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 範囲外: 追加のキーは無視され、accepted だけで判定する
    def test_run_ignores_extra_keys(self):
        result = wire.run({"accepted": True, "extra": 123})
        self.assertEqual(result, {"ok": True, "problems": []})

    # neo_license_accept_check に accepted の値がそのまま渡されることを確かめる
    def test_run_passes_accepted_to_neo(self):
        calls = []

        # 呼び出しを記録しつつ、本物の neo と同じ結果を返す（inspect できるように関数で包む）
        def recorder(accepted: bool) -> dict:
            calls.append(accepted)
            return wire.neo_license_accept_check(accepted)

        with mock.patch.object(wire, "_TARGET", recorder):
            out = wire.run({"accepted": False})
        self.assertEqual(calls, [False])
        self.assertEqual(out, {"ok": False, "problems": ["利用条件への同意が必要"]})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda accepted: True):
            out = wire.run({"accepted": True})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"accepted": False, "extra": [1, 2]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_license_accept_check_op")


if __name__ == "__main__":
    unittest.main()
