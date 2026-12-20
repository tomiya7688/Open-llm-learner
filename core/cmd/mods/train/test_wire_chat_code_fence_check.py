# wire_chat_code_fence_check の試験（unittest）。正常系、範囲外、必須キー欠落、型違い、params の型違い、戻り値の包み、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_code_fence_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["偶数と奇数の個数で ok と problems が正しいことを確かめる","負の数と必須キー欠落、型違い（bool を含む）で ValueError になることを確かめる","params が省略・None・list の時の扱いを確かめる","run が params を変更しないことを確かめる","dict 以外の戻り値が {\"result\": 値} に包まれることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_code_fence_check as wire


class TestWireChatCodeFenceCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、戻り値の包み、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 0 個（コードブロックなし）は ok になる
    def test_run_returns_ok_for_zero_fences(self):
        result = wire.run({"fence_count": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 偶数個（対になっている）は ok になる
    def test_run_returns_ok_for_even_fences(self):
        result = wire.run({"fence_count": 4})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 奇数個（閉じ忘れ）は ok が False で、problems に一件入る
    def test_run_reports_problem_for_odd_fences(self):
        result = wire.run({"fence_count": 3})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["コードブロックが閉じていない"])

    # 範囲外: 負の数は ValueError にする
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fence_count": -1})

    # 必須キー（fence_count）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 型が違う時（int でない値、bool を含む）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, "3", 1.0, [1], b"1", True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"fence_count": bad})

    # params が省略された時は {} とみなされ、必須キー欠落の ValueError になる
    def test_run_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が None の時は TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["fence_count"])

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"fence_count": 2, "extra": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 対象関数が dict 以外を返した時は {"result": 値} に包む
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda fence_count: 7):
            result = wire.run({"fence_count": 1})
        self.assertEqual(result, {"result": 7})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_code_fence_check_op")


if __name__ == "__main__":
    unittest.main()
