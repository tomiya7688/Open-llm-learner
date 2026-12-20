# wire_caption_length_check の試験（unittest）。正常系、必須キー欠落、型違い、params の型違い、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_caption_length_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な長さの文字列で ok が返ることを確かめる","上限超えの文字列で ok が False になることを確かめる","必須キーが無い時に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_caption_length_check as wire


class TestWireCaptionLengthCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 上限以下の文字列は ok になる
    def test_run_returns_ok_for_short_caption(self):
        result = wire.run({"caption": "こんにちは"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 上限ちょうど（500 文字）は ok になる
    def test_run_accepts_exact_max_length(self):
        result = wire.run({"caption": "a" * 500})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 空文字は 0 文字として ok になる
    def test_run_accepts_empty_caption(self):
        result = wire.run({"caption": ""})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 上限を超えた文字列は ok が False で、problems に一件入る
    def test_run_reports_problem_for_too_long_caption(self):
        result = wire.run({"caption": "a" * 501})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 正常系: params を省略した時は空の dict として扱われ、必須キー欠落の ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（caption）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 型が違う時（str でない値、bool を含む）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, True, b"abc", ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"caption": bad})

    # params が dict でない時（list、None、str）は TypeError にする
    def test_run_non_dict_params_raises_type_error(self):
        for bad in (["caption"], None, "caption"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # params は変更されない
    def test_run_does_not_mutate_params(self):
        params = {"caption": "abc"}
        wire.run(params)
        self.assertEqual(params, {"caption": "abc"})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_caption_length_check_op")


if __name__ == "__main__":
    unittest.main()
