# wire_char_ratio_check の試験（unittest）。正常系、必須キー欠落、型違い、params の型違い、params 省略、params の非変更、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_char_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な文字列で結果が返ることを確かめる","空文字と全角混じりの割合が期待どおりになることを確かめる","必須キーが無い時に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","params を省略した時と None の時の振る舞いを確かめる","params が変更されないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_char_ratio_check as wire


class TestWireCharRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: ASCII だけの文字列は割合 100% になる
    def test_run_returns_full_ratio_for_ascii_text(self):
        result = wire.run({"text": "Hello, World! 123"})
        self.assertEqual(result, {"ratio": 1.0, "text": "ASCII 100%"})

    # 正常系: 全角を含む文字列は割合が小数 3 桁、表示が四捨五入の整数になる（2/3 → 67%）
    def test_run_reports_partial_ratio_for_mixed_text(self):
        result = wire.run({"text": "abあ"})
        self.assertEqual(result, {"ratio": 0.667, "text": "ASCII 67%"})

    # 正常系: 空文字は割合 0 として扱う
    def test_run_returns_zero_for_empty_text(self):
        result = wire.run({"text": ""})
        self.assertEqual(result, {"ratio": 0.0, "text": "ASCII 0%"})

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, b"abc", ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["text"])

    # params を省略した時は空の dict とみなし、必須キー欠落で ValueError にする
    def test_run_omitted_params_is_treated_as_empty_dict(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が None の時は dict でないため TypeError にする
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # params は変更されない
    def test_run_does_not_modify_params(self):
        params = {"text": "abあ"}
        wire.run(params)
        self.assertEqual(params, {"text": "abあ"})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_char_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
