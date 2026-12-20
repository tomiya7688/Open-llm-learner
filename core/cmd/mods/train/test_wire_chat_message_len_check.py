# wire_chat_message_len_check の試験（unittest）。正常系、範囲外（上限超え・負の長さ・上限 0）、必須キー欠落、型違い（bool を含む）、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_message_len_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下・上限と同じ長さで ok になることを確かめる","上限を超えると ok が False になり problems に一件入ることを確かめる","負の長さ・上限 0 で ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_message_len_check as wire


class TestWireChatMessageLenCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 長さが上限より短ければ ok になり、problems は空になる
    def test_run_returns_ok_when_length_is_under_limit(self):
        result = wire.run({"length": 3, "limit": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 長さがちょうど上限と同じなら ok になる（上限は許す）
    def test_run_returns_ok_when_length_equals_limit(self):
        result = wire.run({"length": 10, "limit": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 長さ 0 は上限以下なので ok になる
    def test_run_returns_ok_for_zero_length(self):
        result = wire.run({"length": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 長さが上限を超えると ok が False で、problems に「発言が長すぎる」が一件入る
    def test_run_reports_problem_when_length_exceeds_limit(self):
        for length, limit in ((11, 10), (2, 1), (1000, 999)):
            with self.subTest(length=length, limit=limit):
                result = wire.run({"length": length, "limit": limit})
                self.assertEqual(result, {"ok": False, "problems": ["発言が長すぎる"]})

    # 範囲外: 負の長さは target の検査で ValueError になる
    def test_run_negative_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": -1, "limit": 10})

    # 範囲外: 上限が 0 以下（1 未満）は target の検査で ValueError になる
    def test_run_limit_below_one_raises_value_error(self):
        for limit in (0, -5):
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    wire.run({"length": 3, "limit": limit})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（length・limit）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        cases = ({}, {"length": 3}, {"limit": 10}, {"len": 3, "limit": 10})
        for params in cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        bad_values = (None, "3", 3.0, b"3", [3])
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"length": bad, "limit": 10})
                with self.assertRaises(ValueError):
                    wire.run({"length": 3, "limit": bad})

    # bool は int の下位型だが、完全一致で確かめるので ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": True, "limit": 10})
        with self.assertRaises(ValueError):
            wire.run({"length": 3, "limit": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([3, 10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"length": 20, "limit": 10}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_message_len_check_op")


if __name__ == "__main__":
    unittest.main()
