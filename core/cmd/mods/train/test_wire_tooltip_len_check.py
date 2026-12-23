# wire_tooltip_len_check の試験（unittest）。正常系（上限以内・上限ちょうど・上限超え）、境界（空文字・上限 1）、必須キー欠落、型違い（text・limit・bool）、limit が 1 未満、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_tooltip_len_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以内の文字数が ok が True になることを確かめる","上限ちょうどが ok になることを確かめる","上限を超えると ok が False と問題の一覧になることを確かめる","日本語の文字数が len で数えられることを確かめる","必須キー（text・limit）が無い時に ValueError になることを確かめる","型が違う時（text が str でない、limit が int でない、limit が bool）に ValueError になることを確かめる","limit が 1 未満の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_tooltip_len_check as wire


class TestWireTooltipLenCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 上限以内の文字数なら ok が True で problems が空になる
    def test_run_ok_within_limit(self):
        result = wire.run({"text": "短い文", "limit": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 文字数が上限ちょうどなら ok が True になる
    def test_run_ok_at_exact_limit(self):
        result = wire.run({"text": "abcde", "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 文字数が上限を超えると ok が False で、理由が一件の problems になる
    def test_run_over_limit_reports_problem(self):
        result = wire.run({"text": "abcdef", "limit": 5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 空文字は長さ 0 として扱い、上限 1 以上なら ok になる
    def test_run_empty_text_is_ok(self):
        result = wire.run({"text": "", "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 日本語も len で一文字ずつ数えられる（5 文字は上限 5 以内、上限 4 では超過）
    def test_run_counts_japanese_by_len(self):
        self.assertTrue(wire.run({"text": "あいうえお", "limit": 5})["ok"])
        self.assertFalse(wire.run({"text": "あいうえお", "limit": 4})["ok"])

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 5})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"text": "abc"})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（text が str でない）は ValueError にする
    def test_run_non_str_text_raises_value_error(self):
        for bad in (123, None, ["a"], b"abc"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad, "limit": 5})

    # 型が違う時（limit が int でない）は ValueError にする
    def test_run_non_int_limit_raises_value_error(self):
        for bad in ("5", 5.0, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "abc", "limit": bad})

    # 型が違う時（limit が bool）は int の型違いとして ValueError にする
    def test_run_bool_limit_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "abc", "limit": bad})

    # 範囲外: limit が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_limit_below_one_raises_value_error(self):
        for bad in (0, -3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "abc", "limit": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"text": "abc", "limit": 5}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda text, limit: True):
            out = wire.run({"text": "abc", "limit": 5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"text": "abcdef", "limit": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_tooltip_len_check_op")


if __name__ == "__main__":
    unittest.main()
