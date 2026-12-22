# wire_env_name_check の試験（unittest）。正常系（形式に合う名前・合わない名前）、境界（空文字・末尾改行・数字や _ を含む名前）、必須キー欠落、型違い（str でない・bool）、params の型違い（list・None）、非 dict の結果の包み、dict の結果の通過、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_env_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["大文字で始まり大文字・数字・_ のみの名前で result が True になることを確かめる","小文字や先頭が数字の名前で result が False になることを確かめる","空文字と末尾改行を含む名前で False になることを確かめる","params を省略すると name が無いので ValueError になることを確かめる","name のキーが無い時に ValueError になることを確かめる","name が str 以外（int・None・list・bool）の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","関数の戻り値が dict の時にそのまま返ることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_env_name_check as wire


class TestWireEnvNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 大文字で始まり大文字のみの名前は True を含む result を返す
    def test_run_valid_upper_name_returns_true(self):
        result = wire.run({"name": "HOME"})
        self.assertEqual(result, {"result": True})

    # 正常系: 大文字・数字・_ を含む名前も True になる
    def test_run_valid_name_with_digits_and_underscore(self):
        result = wire.run({"name": "A_1_B2"})
        self.assertEqual(result, {"result": True})

    # 範囲外: 小文字を含む名前は False になる
    def test_run_lowercase_name_returns_false(self):
        result = wire.run({"name": "home"})
        self.assertEqual(result, {"result": False})

    # 範囲外: 先頭が数字の名前は False になる
    def test_run_name_starting_with_digit_returns_false(self):
        result = wire.run({"name": "1ABC"})
        self.assertEqual(result, {"result": False})

    # 境界: 空文字は形式に合わないので False になる
    def test_run_empty_name_returns_false(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"result": False})

    # 境界: 末尾に改行があると全体一致しないので False になる
    def test_run_trailing_newline_returns_false(self):
        result = wire.run({"name": "HOME\n"})
        self.assertEqual(result, {"result": False})

    # 省略: params を省略すると name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "HOME"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, None, ["HOME"], 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（bool）は str ではないので ValueError にする
    def test_run_bool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"name": "HOME"}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: "x"):
            out = wire.run({"name": "HOME"})
        self.assertEqual(out, {"result": "x"})

    # 戻り値が dict の時はそのまま返し、二重に包まない
    def test_run_passes_through_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: {"ok": 1}):
            out = wire.run({"name": "HOME"})
        self.assertEqual(out, {"ok": 1})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "HOME", "extra": 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_env_name_check_op")


if __name__ == "__main__":
    unittest.main()
