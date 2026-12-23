# wire_role_prompt_check の試験（unittest）。正常系（問題なし）、問題あり（空・改行・長さ超過）、複数問題の順序、必須キー欠落、型違い（text・max_len・bool）、max_len の範囲外、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_role_prompt_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い時に ok が True で problems が空になることを確かめる","空・改行・長さ超過の各問題が problems に入ることを確かめる","複数の問題が検査順に並ぶことを確かめる","必須キー（text・max_len）が無い時に ValueError になることを確かめる","型が違う時（text が str でない、max_len が int でない、bool）に ValueError になることを確かめる","max_len が 1 未満の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時に必須キー欠落の ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_role_prompt_check as wire


class TestWireRolePromptCheck(unittest.TestCase):
    # {"責務":"run の正常系・問題あり・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空でなく改行が無く上限以下なら ok が True で problems が空になる
    def test_run_ok_when_text_is_valid(self):
        result = wire.run({"text": "あなたは校正者です", "max_len": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 長さがちょうど上限と同じなら問題にならない
    def test_run_length_equal_to_max_is_ok(self):
        result = wire.run({"text": "abcde", "max_len": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空文字は「空」の問題になる
    def test_run_empty_text_reports_empty(self):
        result = wire.run({"text": "", "max_len": 10})
        self.assertEqual(result, {"ok": False, "problems": ["空"]})

    # 範囲外: 改行を含むと「改行」の問題になる
    def test_run_newline_reports_newline(self):
        result = wire.run({"text": "一行目\n二行目", "max_len": 50})
        self.assertEqual(result, {"ok": False, "problems": ["改行"]})

    # 範囲外: 復帰文字（\r）も改行として扱う
    def test_run_carriage_return_reports_newline(self):
        result = wire.run({"text": "a\rb", "max_len": 50})
        self.assertEqual(result, {"ok": False, "problems": ["改行"]})

    # 範囲外: 長さが上限を超えると「長さの上限」の問題になる
    def test_run_too_long_reports_length(self):
        result = wire.run({"text": "abcdef", "max_len": 5})
        self.assertEqual(result, {"ok": False, "problems": ["長さの上限"]})

    # 範囲外: 複数の問題は検査順（空・改行・長さ）に並ぶ
    def test_run_keeps_order_of_multiple_problems(self):
        result = wire.run({"text": "a\nb", "max_len": 1})
        self.assertEqual(result, {"ok": False, "problems": ["改行", "長さの上限"]})

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_len": 10})

    # 必須キー（max_len）が無い時は ValueError にする
    def test_run_missing_max_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"text": "a"})

    # 型が違う時（text が str でない）は ValueError にする
    def test_run_non_str_text_raises_value_error(self):
        for bad in (1, None, ["a"], b"a"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad, "max_len": 10})

    # 型が違う時（max_len が int でない、または bool）は ValueError にする
    def test_run_non_int_max_len_raises_value_error(self):
        for bad in ("10", 1.5, None, True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "a", "max_len": bad})

    # 範囲外: max_len が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_max_len_below_one_raises_value_error(self):
        for bad in (0, -3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "a", "max_len": bad})

    # 省略: params を省略すると空の dict とみなされ、text が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["a", 10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda text, max_len: True):
            out = wire.run({"text": "a", "max_len": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"text": "a\nb", "max_len": 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_role_prompt_check_op")


if __name__ == "__main__":
    unittest.main()
