# wire_min_length_check の試験（unittest）。正常系（下限以上・下限ちょうど・下限割れ）、文字数の数え方（コードポイント）、空文字と下限 0、省略・非 dict の params、必須キー欠落、型違い（text・minimum・bool）、負の下限、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_min_length_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["下限以上の時に ok が True で問題が空になることを確かめる","下限ちょうどは合格になることを確かめる","下限割れの時に ok が False で問題が一件になることを確かめる","文字数はコードポイントで数えることを確かめる","必須キー（text・minimum）が無い時に ValueError になることを確かめる","型が違う時（text が str でない、minimum が int でない、bool）に ValueError になることを確かめる","負の下限は neo 側の ValueError になることを確かめる","params が省略・list・None の時の振る舞いを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_min_length_check as wire


class TestWireMinLengthCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 下限より長い文字列は ok が True で問題が空になる
    def test_run_ok_when_longer_than_minimum(self):
        result = wire.run({"text": "abcd", "minimum": 2})
        self.assertEqual(result, {"ok": True, "problems": [], "length": 4})

    # 境界: 文字数が下限ちょうどなら合格にする
    def test_run_ok_when_length_equals_minimum(self):
        result = wire.run({"text": "abc", "minimum": 3})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["length"], 3)

    # 範囲外: 下限未満なら ok が False で、理由が一件だけ入る
    def test_run_reports_problem_when_shorter_than_minimum(self):
        result = wire.run({"text": "ab", "minimum": 5})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["文字数 2 が下限 5 未満です"])
        self.assertEqual(result["length"], 2)

    # 境界: 下限 0 と空文字なら合格になる
    def test_run_empty_text_with_zero_minimum_is_ok(self):
        result = wire.run({"text": "", "minimum": 0})
        self.assertEqual(result, {"ok": True, "problems": [], "length": 0})

    # 範囲外: 空文字で下限 1 なら下限割れになる
    def test_run_empty_text_below_minimum(self):
        result = wire.run({"text": "", "minimum": 1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 数え方: 文字数はコードポイント数で数える（日本語は一文字ずつ、絵文字も一文字）
    def test_run_counts_code_points(self):
        self.assertEqual(wire.run({"text": "あい", "minimum": 2})["length"], 2)
        self.assertEqual(wire.run({"text": "👍", "minimum": 2})["ok"], False)

    # 省略: params を省略すると空の dict とみなされ、text が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"minimum": 2})

    # 必須キー（minimum）が無い時は ValueError にする
    def test_run_missing_minimum_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"text": "ab"})

    # 型が違う時（text が str でない）は ValueError にする
    def test_run_non_str_text_raises_value_error(self):
        for bad in (12, None, ["a"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad, "minimum": 1})

    # 型が違う時（minimum が int でない）は ValueError にする。bool と小数も含む
    def test_run_non_int_minimum_raises_value_error(self):
        for bad in (True, False, 1.0, "2", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "ab", "minimum": bad})

    # 範囲外: 負の下限は neo 側の ValueError がそのまま出る
    def test_run_negative_minimum_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"text": "ab", "minimum": -1})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"text": "ab", "minimum": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda text, minimum: True):
            out = wire.run({"text": "ab", "minimum": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"text": "ab", "minimum": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_min_length_check_op")


if __name__ == "__main__":
    unittest.main()
