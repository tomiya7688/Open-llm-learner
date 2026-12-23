# wire_prompt_tokens_fit_check の試験（unittest）。正常系（収まる・境界の 0.9 倍ちょうど）、範囲外（0.9 倍を超える・超過の problems）、値の範囲外（負の入力・文脈長 0 以下）、必須キー欠落、型違い（str・float・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_prompt_tokens_fit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["入力が文脈長の 0.9 倍以下の時に ok が True で problems が空になることを確かめる","0.9 倍ちょうどの境界で ok になることを確かめる","0.9 倍を超えた時に「入力が長すぎる」の problems になることを確かめる","prompt_tokens が負、または context_len が 0 の時に ValueError になることを確かめる","必須キー（prompt_tokens・context_len）が無い時に ValueError になることを確かめる","型が違う時（str・float・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_prompt_tokens_fit_check as wire


class TestWirePromptTokensFitCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 入力が文脈長より十分小さい時は ok が True で problems は空
    def test_run_ok_when_prompt_well_below_context(self):
        result = wire.run({"prompt_tokens": 100, "context_len": 1000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 入力がちょうど文脈長の 0.9 倍（9 と 10）の時は収まるとして ok が True
    def test_run_ok_at_exact_ninety_percent_boundary(self):
        result = wire.run({"prompt_tokens": 9, "context_len": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 入力が 0.9 倍をわずかに超える（91 と 100）時は ok が False
    def test_run_not_ok_just_above_boundary(self):
        result = wire.run({"prompt_tokens": 91, "context_len": 100})
        self.assertEqual(result, {"ok": False, "problems": ["入力が長すぎる"]})

    # 範囲外: 入力が文脈長と同じ時は超過として problems に載る
    def test_run_not_ok_when_prompt_equals_context(self):
        result = wire.run({"prompt_tokens": 10, "context_len": 10})
        self.assertEqual(result, {"ok": False, "problems": ["入力が長すぎる"]})

    # 境界: 入力が 0 の時は収まるとして ok が True
    def test_run_zero_prompt_is_ok(self):
        result = wire.run({"prompt_tokens": 0, "context_len": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: prompt_tokens が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"prompt_tokens": -1, "context_len": 10})

    # 範囲外: context_len が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_context_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"prompt_tokens": 1, "context_len": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（prompt_tokens）が無い時は ValueError にする
    def test_run_missing_prompt_tokens_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"context_len": 10})

    # 必須キー（context_len）が無い時は ValueError にする
    def test_run_missing_context_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"prompt_tokens": 1})

    # 型が違う時（str・float・bool）は ValueError にする（bool は整数として扱わない）
    def test_run_wrong_types_raise_value_error(self):
        cases = [
            {"prompt_tokens": "5", "context_len": 10},
            {"prompt_tokens": 5.0, "context_len": 10},
            {"prompt_tokens": True, "context_len": 10},
            {"prompt_tokens": 5, "context_len": False},
            {"prompt_tokens": 5, "context_len": None},
        ]
        for bad in cases:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run(bad)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10, 100])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda prompt_tokens, context_len: True):
            out = wire.run({"prompt_tokens": 1, "context_len": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"prompt_tokens": 95, "context_len": 100}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_prompt_tokens_fit_check_op")


if __name__ == "__main__":
    unittest.main()
