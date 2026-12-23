# wire_system_prompt_len_check の試験（unittest）。正常系（上限以内・上限ちょうど・超過）、範囲外（上限1未満）、必須キー欠落、型違い（prompt・max_len・bool）、params の型違い（list・None）、省略時の挙動、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_system_prompt_len_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以内の時に ok が True で problems が空になることを確かめる","上限ちょうどの時に ok が True になることを確かめる","超過の時に ok が False で「長すぎる」が入ることを確かめる","max_len が 1 未満の時に neo 側の ValueError になることを確かめる","必須キー（prompt・max_len）が無い時に ValueError になることを確かめる","型が違う時（prompt が str でない、max_len が int でない、bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると必須キー欠落で ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_system_prompt_len_check as wire


class TestWireSystemPromptLenCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 上限以内なら ok が True で problems は空
    def test_run_ok_when_within_limit(self):
        result = wire.run({"prompt": "abc", "max_len": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 文字数が上限ちょうどなら ok が True（上限ちょうどは ok とする）
    def test_run_ok_at_exact_limit(self):
        result = wire.run({"prompt": "abcde", "max_len": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 上限を一文字でも超えたら ok が False で「長すぎる」が一件入る
    def test_run_over_limit_reports_problem(self):
        result = wire.run({"prompt": "abcdef", "max_len": 5})
        self.assertEqual(result, {"ok": False, "problems": ["長すぎる"]})

    # 境界: 空文字は上限 1 でも ok が True
    def test_run_empty_prompt_is_ok(self):
        result = wire.run({"prompt": "", "max_len": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 文字数は len（コードポイント数）で数える（日本語も一文字と数える）
    def test_run_counts_code_points(self):
        result = wire.run({"prompt": "あいうえお", "max_len": 5})
        self.assertEqual(result, {"ok": True, "problems": []})
        result = wire.run({"prompt": "あいうえおか", "max_len": 5})
        self.assertEqual(result, {"ok": False, "problems": ["長すぎる"]})

    # 範囲外: max_len が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_max_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"prompt": "a", "max_len": 0})

    # 必須キー（prompt）が無い時は ValueError にする
    def test_run_missing_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_len": 5})

    # 必須キー（max_len）が無い時は ValueError にする
    def test_run_missing_max_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"prompt": "abc"})

    # 型が違う時（prompt が str でない）は ValueError にする
    def test_run_non_str_prompt_raises_value_error(self):
        for bad in (123, None, ["a"], b"abc"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"prompt": bad, "max_len": 5})

    # 型が違う時（max_len が int でない）や bool は ValueError にする（bool は整数として扱わない）
    def test_run_non_int_max_len_raises_value_error(self):
        for bad in ("5", 5.0, None, True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"prompt": "abc", "max_len": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"prompt": "abc", "max_len": 5}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda prompt, max_len: True):
            out = wire.run({"prompt": "abc", "max_len": 5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"prompt": "abcdef", "max_len": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_system_prompt_len_check_op")


if __name__ == "__main__":
    unittest.main()
