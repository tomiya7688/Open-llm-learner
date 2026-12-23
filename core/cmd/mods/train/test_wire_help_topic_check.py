# wire_help_topic_check の試験（unittest）。正常系（範囲内）、境界（1 文字・40 文字・41 文字）、範囲外（空・改行・復帰）、省略、必須キー欠落、型違い（str でない・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値、余分なキーの無視を確かめる。
# {"責務":{"module":"wire_help_topic_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の項目名で ok が True になることを確かめる","1 文字と 40 文字は範囲内、41 文字は範囲外になることを確かめる","空の文字列や改行・復帰を含む時は ok が False と問題文を返すことを確かめる","params を省略すると空の dict とみなされ、topic が無いので ValueError になることを確かめる","必須キー（topic）が無い時に ValueError になることを確かめる","型が違う時（str でない、bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる","余分なキーが無視されることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_help_topic_check as wire


class TestWireHelpTopicCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の項目名なら ok が True で problems は空になる
    def test_run_ok_for_valid_topic(self):
        result = wire.run({"topic": "使い方"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 1 文字は範囲内（下限）
    def test_run_accepts_one_character(self):
        result = wire.run({"topic": "a"})
        self.assertTrue(result["ok"])

    # 境界: 40 文字は範囲内（上限）
    def test_run_accepts_forty_characters(self):
        result = wire.run({"topic": "a" * 40})
        self.assertTrue(result["ok"])

    # 範囲外: 41 文字は範囲外で ok が False になり、問題文が一件入る
    def test_run_rejects_forty_one_characters(self):
        result = wire.run({"topic": "a" * 41})
        self.assertEqual(result, {"ok": False, "problems": ["項目名が不正"]})

    # 範囲外: 空の文字列は ok が False になる
    def test_run_rejects_empty_topic(self):
        result = wire.run({"topic": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["項目名が不正"])

    # 範囲外: 改行や復帰を含む項目名は ok が False になる
    def test_run_rejects_line_breaks(self):
        for bad in ("a\nb", "a\rb", "\n"):
            with self.subTest(bad=bad):
                result = wire.run({"topic": bad})
                self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、topic が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（topic）が無い時は ValueError にする
    def test_run_missing_topic_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "使い方"})

    # 型が違う時（str でない）は ValueError にする
    def test_run_non_str_topic_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"topic": bad})

    # 型が違う時（bool）は str の型違いとして ValueError にする
    def test_run_bool_topic_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"topic": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["使い方"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda topic: True):
            out = wire.run({"topic": "使い方"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"topic": "使い方"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_help_topic_check_op")

    # 余分なキーは neo 関数の引数ではないので無視され、結果は通常どおり返る
    def test_run_ignores_extra_keys(self):
        result = wire.run({"topic": "使い方", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})


if __name__ == "__main__":
    unittest.main()
