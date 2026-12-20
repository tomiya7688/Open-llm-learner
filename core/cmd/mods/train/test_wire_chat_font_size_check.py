# wire_chat_font_size_check の試験（unittest）。正常系、範囲外（下限未満・上限超え）、必須キー欠落、型違い（bool を含む）、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_font_size_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["下限 10 と上限 28 の境界が ok になることを確かめる","典型的な値が ok になることを確かめる","下限未満・上限超えで ok が False になり problems に一件入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_font_size_check as wire


class TestWireChatFontSizeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲の下限（10）は ok になり、problems は空になる
    def test_run_returns_ok_for_min_boundary(self):
        result = wire.run({"value": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲の上限（28）は ok になり、problems は空になる
    def test_run_returns_ok_for_max_boundary(self):
        result = wire.run({"value": 28})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲内の典型的な値（14）は ok になる
    def test_run_returns_ok_for_typical_value(self):
        result = wire.run({"value": 14})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限未満（9, 0, 負の値）は ok が False で、problems に一件入る
    def test_run_reports_problem_below_range(self):
        for value in (9, 0, -1):
            with self.subTest(value=value):
                result = wire.run({"value": value})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 上限超え（29, 100）は ok が False で、problems に一件入る
    def test_run_reports_problem_above_range(self):
        for value in (29, 100):
            with self.subTest(value=value):
                result = wire.run({"value": value})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（value）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、value が無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size": 14})

    # 型が違う時（int でない値）は ValueError にする。bool・小数・文字列・None・リストを含む
    def test_run_wrong_type_raises_value_error(self):
        for bad in (True, False, 14.0, "14", None, [14]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([14])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": 30}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_font_size_check_op")


if __name__ == "__main__":
    unittest.main()
