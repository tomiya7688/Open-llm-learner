# wire_openai_model_id_check の試験（unittest）。正常系（形式が正しい・範囲内）、範囲外（不正文字・空・129 字・非 ASCII）、境界（1 字・128 字）、必須キー欠落、型違い（int・bool・None）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_openai_model_id_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい形式の識別名で ok が True になることを確かめる","不正な文字を含む時に ok が False と問題の一覧になることを確かめる","空文字と 129 字は範囲外として ok が False になることを確かめる","1 字と 128 字の境界が ok になることを確かめる","model_id が無い時に ValueError になることを確かめる","型が違う時（int・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","neo の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_openai_model_id_check as wire


class TestWireOpenaiModelIdCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英数字・ハイフン・ドット・コロン・スラッシュだけの識別名は ok が True になる
    def test_run_accepts_valid_model_id(self):
        result = wire.run({"model_id": "openai/gpt-4o-mini:ft-1.0"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 許されない文字（空白）を含む時は ok が False と問題の一覧になる
    def test_run_rejects_space_in_model_id(self):
        result = wire.run({"model_id": "gpt 4o"})
        self.assertEqual(result, {"ok": False, "problems": ["識別名の形式が違う"]})

    # 範囲外: 日本語など非 ASCII の文字を含む時は ok が False になる
    def test_run_rejects_non_ascii_model_id(self):
        result = wire.run({"model_id": "モデル-1"})
        self.assertFalse(result["ok"])

    # 範囲外: 空文字は長さ違いとして ok が False になる
    def test_run_rejects_empty_model_id(self):
        result = wire.run({"model_id": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["識別名の形式が違う"])

    # 境界: 1 字の識別名は ok が True になる
    def test_run_accepts_one_character(self):
        result = wire.run({"model_id": "a"})
        self.assertTrue(result["ok"])

    # 境界: 128 字ちょうどは ok が True、129 字は ok が False になる
    def test_run_length_boundary_128_and_129(self):
        self.assertTrue(wire.run({"model_id": "a" * 128})["ok"])
        self.assertFalse(wire.run({"model_id": "a" * 129})["ok"])

    # 必須キー（model_id）が無い時は ValueError にする
    def test_run_missing_model_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "gpt-4o"})

    # 省略: params を省略すると空の dict とみなされ、model_id が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str でない）は ValueError にする
    def test_run_non_str_model_id_raises_value_error(self):
        for bad in (1, 1.5, None, ["gpt-4o"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"model_id": bad})

    # 型が違う時（bool）は int と同様に str の型違いとして ValueError にする
    def test_run_bool_model_id_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"model_id": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["gpt-4o"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda model_id: True):
            out = wire.run({"model_id": "gpt-4o"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"model_id": "gpt-4o"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_openai_model_id_check_op")


if __name__ == "__main__":
    unittest.main()
