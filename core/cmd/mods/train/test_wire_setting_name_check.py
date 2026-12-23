# wire_setting_name_check の試験（unittest）。正常系（命名規則に合う・合わない）、境界（長さの上限と下限、末尾の改行）、必須キー欠落、型違い、params の型違い（省略・list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_setting_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["命名規則に合う設定名で ok が True になることを確かめる","先頭の数字や大文字などで ok が False と problems の一行になることを確かめる","長さの上限（48 文字）と末尾の改行の扱いを確かめる","name が無い時と型が違う時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_setting_name_check as wire


class TestWireSettingNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 命名規則に合う設定名は ok が True で problems が空になる
    def test_run_accepts_valid_name(self):
        result = wire.run({"name": "log_level2"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 英小文字一字だけの設定名も合格する
    def test_run_accepts_single_letter(self):
        result = wire.run({"name": "a"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 先頭が数字の設定名は不合格で、問題文が一件入る
    def test_run_rejects_leading_digit(self):
        result = wire.run({"name": "1abc"})
        self.assertEqual(result, {"ok": False, "problems": ["設定名の形式が不正です"]})

    # 範囲外: 大文字を含む設定名は不合格になる
    def test_run_rejects_uppercase(self):
        result = wire.run({"name": "LogLevel"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: ハイフンや空白など許されない文字を含む設定名は不合格になる
    def test_run_rejects_disallowed_characters(self):
        for bad in ("log-level", "log level", "log.level"):
            with self.subTest(bad=bad):
                self.assertFalse(wire.run({"name": bad})["ok"])

    # 境界: 空文字列は先頭の英小文字が無いので不合格になる
    def test_run_rejects_empty_string(self):
        self.assertFalse(wire.run({"name": ""})["ok"])

    # 境界: 長さ 48 文字は合格し、49 文字は不合格になる
    def test_run_length_boundary(self):
        at_limit = "a" * 48
        over_limit = "a" * 49
        self.assertTrue(wire.run({"name": at_limit})["ok"])
        self.assertFalse(wire.run({"name": over_limit})["ok"])

    # 境界: 末尾に改行があると fullmatch で不合格になる（re.match の取りこぼしを防ぐ）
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
        for bad in (1, None, ["abc"], b"abc"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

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
        params = {"name": "Bad-Name"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_setting_name_check_op")


if __name__ == "__main__":
    unittest.main()
