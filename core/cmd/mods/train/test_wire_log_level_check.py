# wire_log_level_check の試験（unittest）。正常系（許容される 4 語）、範囲外（未知の語は problems で返る）、大文字や別名の拒否、必須キー欠落、型違い（level が str でない）、params の型違い、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_log_level_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許容される 4 語（debug info warn error）で ok が True と問題なしになることを確かめる","未知の語で ok が False と「未知のログレベル」の一件になることを確かめる","大文字や前後の空白など別名は未知として扱われることを確かめる","必須キー（level）が無い時に ValueError になることを確かめる","型が違う時（level が str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時は level が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_log_level_check as wire


class TestWireLogLevelCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許容される 4 語はそれぞれ ok が True で problems が空になる
    def test_run_accepts_each_allowed_level(self):
        for level in ("debug", "info", "warn", "error"):
            with self.subTest(level=level):
                result = wire.run({"level": level})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未知の語は ok が False で「未知のログレベル」の一件を返す
    def test_run_unknown_level_returns_problem(self):
        result = wire.run({"level": "trace"})
        self.assertEqual(result, {"ok": False, "problems": ["未知のログレベル"]})

    # 境界: 空の文字列は未知の語として扱う（例外にしない）
    def test_run_empty_string_is_unknown(self):
        result = wire.run({"level": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["未知のログレベル"])

    # 範囲外: 大文字の語は別名として受け付けず、未知として扱う
    def test_run_uppercase_level_is_unknown(self):
        for level in ("DEBUG", "Info", "WARN"):
            with self.subTest(level=level):
                result = wire.run({"level": level})
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["未知のログレベル"])

    # 範囲外: 前後に空白がある語や別名（warning など）も未知として扱う
    def test_run_padded_or_alias_level_is_unknown(self):
        for level in (" info", "info ", "warning", "fatal"):
            with self.subTest(level=level):
                result = wire.run({"level": level})
                self.assertFalse(result["ok"])

    # 必須キー（level）が無い時は ValueError にする
    def test_run_missing_level_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "info"})

    # 省略: params を省略すると空の dict とみなされ、level が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（level が str でない）は ValueError にする
    def test_run_non_str_level_raises_value_error(self):
        for bad in (1, None, ["info"], True, b"info"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"level": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["info"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda level: True):
            out = wire.run({"level": "info"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"level": "trace"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_log_level_check_op")


if __name__ == "__main__":
    unittest.main()
