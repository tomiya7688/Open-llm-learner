# wire_tool_name_check の試験（unittest）。正常系（命名規則に合う・合わない）、境界（最小・最大の長さ、末尾改行）、型違い（非 str・None・bool）、必須キー欠落、params の型違い（list・None・省略）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_tool_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["命名規則に合うツール名で ok が True と空の problems になることを確かめる","命名規則に合わないツール名で ok が False になることを確かめる","長さの境界（1 文字・32 文字・33 文字）を確かめる","末尾改行を含むツール名が不合格になることを確かめる","name が str 以外の時に ValueError になることを確かめる","name が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると name が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_tool_name_check as wire


class TestWireToolNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 命名規則に合うツール名は ok が True で problems が空になる
    def test_run_accepts_valid_name(self):
        result = wire.run({"name": "search_docs2"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 命名規則に合わないツール名は ok が False で problems に一件入る
    def test_run_rejects_invalid_name(self):
        result = wire.run({"name": "Search"})
        self.assertEqual(result, {"ok": False, "problems": ["ツール名の形式が不正です"]})

    # 境界: 1 文字の小文字は合格とする
    def test_run_accepts_single_letter(self):
        self.assertTrue(wire.run({"name": "a"})["ok"])

    # 境界: 32 文字ちょうどは合格、33 文字は不合格とする
    def test_run_length_boundary(self):
        self.assertTrue(wire.run({"name": "a" + "b" * 31})["ok"])
        self.assertFalse(wire.run({"name": "a" + "b" * 32})["ok"])

    # 境界: 空文字は不合格とする
    def test_run_rejects_empty_string(self):
        self.assertFalse(wire.run({"name": ""})["ok"])

    # 範囲外: 末尾改行を含むものは全体一致の判定で不合格とする
    def test_run_rejects_trailing_newline(self):
        self.assertFalse(wire.run({"name": "abc\n"})["ok"])

    # 範囲外: 数字で始まる・ハイフンを含む名前は不合格とする
    def test_run_rejects_bad_characters(self):
        for bad in ("1abc", "a-b", "a b"):
            with self.subTest(bad=bad):
                self.assertFalse(wire.run({"name": bad})["ok"])

    # 型違い: name が str でない時は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "abc"})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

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
        params = {"name": "Bad Name"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_tool_name_check_op")


if __name__ == "__main__":
    unittest.main()
