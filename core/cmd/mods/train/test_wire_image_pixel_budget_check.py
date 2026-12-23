# wire_image_pixel_budget_check の試験（unittest）。収まる・上限超過・8 の倍数でない・小さすぎる・境界（上限と等しい）・複数の問題・bool と float の拒否・必須キー欠落・非 dict の params・max_pixels の範囲外・省略時・OP_NAME・params が変更されないことを確かめる。
# {"責務":{"module":"wire_image_pixel_budget_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["収まる時に ok が True で問題が空になることを確かめる","画素数が上限を超える時に問題が一件になることを確かめる","幅や高さが 8 の倍数でない時に問題になることを確かめる","幅や高さが 8 未満の時に問題になることを確かめる","画素数が上限と等しい時は収まることを確かめる","幅や高さが複数の問題を持つ時に問題が順に並ぶことを確かめる","bool と float の値を ValueError にすることを確かめる","必須キーが無い時に ValueError になることを確かめる","params が dict でない時に TypeError になることを確かめる","max_pixels が 64 未満の時に ValueError になることを確かめる","params を省略した時に必須キー不足として ValueError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_image_pixel_budget_check as wire


class TestWireImagePixelBudgetCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 幅と高さが 8 の倍数で画素数が上限内なら、ok が True で問題が空になる
    def test_fits_budget_is_ok(self):
        result = wire.run({"width": 512, "height": 512, "max_pixels": 300000})
        self.assertEqual(result, {"ok": True, "pixels": 262144, "problems": []})

    # 範囲外: 画素数が上限を超えると問題が一件になり、ok が False になる
    def test_too_many_pixels_reports_problem(self):
        result = wire.run({"width": 1024, "height": 1024, "max_pixels": 500000})
        self.assertFalse(result["ok"])
        self.assertEqual(result["pixels"], 1048576)
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 幅が 8 の倍数でなければ問題になる
    def test_width_not_multiple_of_8_reports_problem(self):
        result = wire.run({"width": 100, "height": 64, "max_pixels": 100000})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 高さが 8 の倍数でなければ問題になる
    def test_height_not_multiple_of_8_reports_problem(self):
        result = wire.run({"width": 64, "height": 100, "max_pixels": 100000})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 幅が 8 未満（0 を含む）なら問題になる
    def test_too_small_side_reports_problem(self):
        for width in (0, 4):
            with self.subTest(width=width):
                result = wire.run({"width": width, "height": 64, "max_pixels": 100000})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 境界: 画素数が上限と等しい時は収まる扱いになる
    def test_pixels_equal_to_budget_is_ok(self):
        result = wire.run({"width": 64, "height": 64, "max_pixels": 4096})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 範囲外: 幅・高さ・画素数の問題が同時にあれば、幅、高さ、画素数の順に並ぶ
    def test_multiple_problems_keep_order(self):
        result = wire.run({"width": 12, "height": 12, "max_pixels": 64})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 3)
        self.assertIn("width", result["problems"][0])
        self.assertIn("height", result["problems"][1])
        self.assertIn("画素数", result["problems"][2])

    # 異常系: bool の値は int の型違いとして ValueError にする
    def test_bool_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": True, "height": 64, "max_pixels": 100000})

    # 異常系: float の値は int の型違いとして ValueError にする
    def test_float_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": 64, "height": 64.0, "max_pixels": 100000})

    # 必須キー（max_pixels）が無い時は ValueError にする
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": 64, "height": 64})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 異常系: params が dict でない時は TypeError にする
    def test_non_dict_params_raises_type_error(self):
        for bad in ([1, 2], None, "64"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # 範囲外: max_pixels が 64 未満なら ValueError にする（neo 側の検査を経由）
    def test_bad_max_pixels_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": 8, "height": 8, "max_pixels": 63})

    # 異常系: max_pixels が bool なら型違いとして ValueError にする
    def test_bool_max_pixels_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": 8, "height": 8, "max_pixels": True})

    # 副作用の確認: run は渡された params を変更しない
    def test_run_does_not_mutate_params(self):
        params = {"width": 100, "height": 64, "max_pixels": 100000}
        original = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, original)

    # 値の確認: OP_NAME が規定の名前と一致する
    def test_op_name(self):
        self.assertEqual(wire.OP_NAME, "utility_image_pixel_budget_check_op")


if __name__ == "__main__":
    unittest.main()
