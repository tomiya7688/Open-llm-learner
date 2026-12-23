# wire_max_length_check の試験（unittest）。正常系（上限以内・超過）、境界（上限ちょうど）、必須キー欠落、型違い（bool を含む）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_max_length_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以内なら ok が True で problems が空になることを確かめる","上限を超えると ok が False で問題が一件になることを確かめる","上限ちょうどは合格になることを確かめる","必須キー（text・maximum）が無い時に ValueError になることを確かめる","型が違う時（text が str でない、maximum が int でない、bool）に ValueError になることを確かめる","maximum が 0 以下の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_max_length_check as wire


class TestWireMaxLengthCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 上限以内なら ok が True で problems は空、length は文字数を返す
    def test_run_ok_when_within_maximum(self):
        result = wire.run({"text": "abc", "maximum": 5})
        self.assertEqual(result, {"ok": True, "problems": [], "length": 3})

    # 範囲外: 上限を超えると ok が False で、問題が一件の一覧になる
    def test_run_reports_problem_when_over_maximum(self):
        result = wire.run({"text": "abcdef", "maximum": 3})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["length"], 6)

    # 境界: 上限ちょうどは合格にする
    def test_run_accepts_exact_maximum(self):
        result = wire.run({"text": "abc", "maximum": 3})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 空文字列は上限 1 以上なら合格にする
    def test_run_accepts_empty_text(self):
        result = wire.run({"text": "", "maximum": 1})
        self.assertEqual(result, {"ok": True, "problems": [], "length": 0})

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"maximum": 3})

    # 必須キー（maximum）が無い時は ValueError にする
    def test_run_missing_maximum_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"text": "abc"})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（text が str でない）は ValueError にする
    def test_run_non_str_text_raises_value_error(self):
        for bad in (123, None, ["a"], b"abc"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad, "maximum": 3})

    # 型が違う時（maximum が int でない）は ValueError にする
    def test_run_non_int_maximum_raises_value_error(self):
        for bad in ("3", 2.5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "abc", "maximum": bad})

    # bool は int の型違いとして ValueError にする（True を 1 とみなさない）
    def test_run_bool_maximum_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "a", "maximum": bad})

    # 範囲外: maximum が 0 以下の時は neo 側の ValueError がそのまま出る
    def test_run_non_positive_maximum_raises_value_error(self):
        for bad in (0, -1):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "abc", "maximum": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"text": "abc", "maximum": 3}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda text, maximum: True):
            out = wire.run({"text": "abc", "maximum": 3})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"text": "abcdef", "maximum": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_max_length_check_op")


if __name__ == "__main__":
    unittest.main()
