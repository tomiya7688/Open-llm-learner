# wire_chat_image_aspect_check の試験（unittest）。正常系（対応する縦横比）、範囲外（対応外の縦横比）、必須キー欠落、型違い、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_image_aspect_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応する縦横比で ok になることを確かめる","対応外の縦横比で ok が False になり problems に一件入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_image_aspect_check as wire


class TestWireChatImageAspectCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 対応する縦横比は ok になり、problems は空になる
    def test_run_returns_ok_for_allowed_aspects(self):
        for aspect in ("1:1", "4:3", "16:9", "3:4", "9:16"):
            with self.subTest(aspect=aspect):
                result = wire.run({"aspect": aspect})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 一覧にない縦横比は ok が False になり、problems に一件入る
    def test_run_reports_problem_for_unsupported_aspect(self):
        for aspect in ("2:1", "21:9", "16:10", "1:2", "", " 1:1", "1：1"):
            with self.subTest(aspect=aspect):
                result = wire.run({"aspect": aspect})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)
                self.assertIn("1:1", result["problems"][0])

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（aspect）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、aspect が無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"ratio": "1:1"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, 1.0, b"1:1", ["1:1"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"aspect": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["1:1"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"aspect": "2:1"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_image_aspect_check_op")


if __name__ == "__main__":
    unittest.main()
