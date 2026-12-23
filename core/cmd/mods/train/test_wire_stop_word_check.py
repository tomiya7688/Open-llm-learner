# wire_stop_word_check の試験（unittest）。正常系（長さ 1 と 64）、範囲外（空、65 文字）、必須キー欠落、型違い（stop が str でない、bool）、params の型違い（list・None）、省略時の挙動、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_stop_word_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な停止文字列で ok が True になることを確かめる","空や 64 文字を超える文字列で problems に「停止文字列が不正」が入ることを確かめる","必須キー（stop）が無い時に ValueError になることを確かめる","型が違う時（stop が str でない、bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","省略時は空の dict として扱われ、stop が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_stop_word_check as wire


class TestWireStopWordCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 1 文字の停止文字列は ok が True で problems が空になる
    def test_run_accepts_single_char(self):
        result = wire.run({"stop": "a"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 64 文字ちょうどは ok が True になる
    def test_run_accepts_exactly_64_chars(self):
        result = wire.run({"stop": "a" * 64})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空の文字列は problems に「停止文字列が不正」が入る
    def test_run_rejects_empty_string(self):
        result = wire.run({"stop": ""})
        self.assertEqual(result, {"ok": False, "problems": ["停止文字列が不正"]})

    # 範囲外: 65 文字は problems に「停止文字列が不正」が入る
    def test_run_rejects_65_chars(self):
        result = wire.run({"stop": "a" * 65})
        self.assertEqual(result, {"ok": False, "problems": ["停止文字列が不正"]})

    # 長さは文字数で数える: 日本語 64 文字は ok が True になる
    def test_run_counts_characters_not_bytes(self):
        result = wire.run({"stop": "あ" * 64})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 必須キー（stop）が無い時は ValueError にする
    def test_run_missing_stop_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 型が違う時（stop が str でない）は ValueError にする
    def test_run_non_str_stop_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"stop": bad})

    # 型が違う時（stop が bool）は str ではないので ValueError にする
    def test_run_bool_stop_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"stop": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["a"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、stop が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda stop: True):
            out = wire.run({"stop": "a"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"stop": "a" * 65}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_stop_word_check_op")


if __name__ == "__main__":
    unittest.main()
