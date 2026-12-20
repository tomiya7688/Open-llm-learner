# wire_chat_message_id_check の試験（unittest）。正常系、範囲外（0・999999 超過・負数）、必須キー欠落、型違い（bool を含む）、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_message_id_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（1・999999 の境界を含む）で ok になることを確かめる","範囲外（0・1000000・負数）で ok が False になり problems に一件入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（str・float・None・bool など）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_message_id_check as wire


class TestWireChatMessageIdCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲の中ほどの番号は ok になり、problems は空になる
    def test_run_returns_ok_for_value_in_range(self):
        result = wire.run({"number": 500000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲の下限 1 と上限 999999 は、どちらも ok になる
    def test_run_returns_ok_at_boundaries(self):
        for number in (1, 999999):
            with self.subTest(number=number):
                result = wire.run({"number": number})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 は ok が False で、problems に理由が一件入る
    def test_run_reports_problem_for_zero(self):
        result = wire.run({"number": 0})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["メッセージ番号は 1 以上 999999 以下である必要があります"]},
        )

    # 範囲外: 上限を超える値（1000000）は ok が False になる
    def test_run_reports_problem_above_max(self):
        result = wire.run({"number": 1000000})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負の数は ok が False になる
    def test_run_reports_problem_for_negative(self):
        for number in (-1, -999999):
            with self.subTest(number=number):
                result = wire.run({"number": number})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（number）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、number が無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"id": 1})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("1", 1.0, None, [1], b"1"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"number": bad})

    # bool は int の仲間だが型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"number": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"number": 0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_message_id_check_op")


if __name__ == "__main__":
    unittest.main()
