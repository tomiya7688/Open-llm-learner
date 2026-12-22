# wire_gpu_name_check の試験（unittest）。正常系（問題なし）、問題あり（空・文字数超過・制御文字）、境界（60 文字ちょうど）、複数問題の順序、必須キー欠落、型違い（名前が str でない・bytes・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_gpu_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い名前で ok が True と空の problems になることを確かめる","空や空白のみの名前で「名前が空です」が出ることを確かめる","61 文字で文字数超過、60 文字ちょうどは問題なしになることを確かめる","制御文字（タブや DEL）で制御文字の問題が出ることを確かめる","複数の問題が検査の順序で並ぶことを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","型が違う時（name が str でない・bytes・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_gpu_name_check as wire


class TestWireGpuNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・問題あり・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 問題の無い名前では ok が True で problems が空になる
    def test_run_ok_for_valid_name(self):
        result = wire.run({"name": "NVIDIA GeForce RTX 4090"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 日本語を含む名前も制御文字でなければ問題なしになる
    def test_run_ok_for_japanese_name(self):
        result = wire.run({"name": "日本語のGPU"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空の名前は「名前が空です」の問題になり ok が False になる
    def test_run_empty_name_reports_problem(self):
        result = wire.run({"name": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["名前が空です"])

    # 範囲外: 空白のみの名前も空として扱われる（制御文字の問題は出ない）
    def test_run_whitespace_only_name_reports_empty(self):
        result = wire.run({"name": "   "})
        self.assertEqual(result, {"ok": False, "problems": ["名前が空です"]})

    # 境界: 60 文字ちょうどは問題なし
    def test_run_length_at_limit_is_ok(self):
        result = wire.run({"name": "a" * 60})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 61 文字は文字数超過の問題になり、現在の文字数を含む
    def test_run_length_over_limit_reports_count(self):
        result = wire.run({"name": "a" * 61})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["名前は 60 文字以内にしてください（現在 61 文字）"],
        )

    # 範囲外: タブ（制御文字）を含む名前は制御文字の問題になる
    def test_run_control_char_reports_problem(self):
        result = wire.run({"name": "GPU\tA"})
        self.assertEqual(result, {"ok": False, "problems": ["名前に制御文字が含まれています"]})

    # 範囲外: DEL（127）も制御文字として問題になる
    def test_run_del_char_reports_problem(self):
        result = wire.run({"name": "GPU\x7f"})
        self.assertEqual(result, {"ok": False, "problems": ["名前に制御文字が含まれています"]})

    # 範囲外: 空白のみで制御文字も含む時は、空・制御文字の順に問題が並ぶ
    def test_run_multiple_problems_keep_check_order(self):
        result = wire.run({"name": "\t"})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["名前が空です", "名前に制御文字が含まれています"]},
        )

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, None, ["GPU"], 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（name が bytes や bool）も ValueError にする
    def test_run_bytes_and_bool_name_raises_value_error(self):
        for bad in (b"GPU", True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["GPU"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "GPU"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない（余分なキーも含めて元のまま）
    def test_run_does_not_modify_params(self):
        params = {"name": "", "extra": 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_gpu_name_check_op")


if __name__ == "__main__":
    unittest.main()
