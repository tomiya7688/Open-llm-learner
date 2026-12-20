# wire_chat_markdown_heading_check の試験（unittest）。正常系（1〜6）、範囲外（0・7・負数・大きい値）、必須キー欠落、型違い、bool の扱い、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_markdown_heading_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["1〜6 の段で ok になることを確かめる","0・7・負数・大きい値で ok が False になり problems に一件入ることを確かめる","必須キー（level）が無い時（省略を含む）に ValueError になることを確かめる","型が違う時（str・float・None など）に ValueError になることを確かめる","bool が関数側の TypeError で弾かれることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_markdown_heading_check as wire


class TestWireChatMarkdownHeadingCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 1〜6 の段は ok になり、problems は空になる
    def test_run_returns_ok_for_levels_1_to_6(self):
        for level in range(1, 7):
            with self.subTest(level=level):
                result = wire.run({"level": level})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 や 7 以上、負数は ok が False になり、problems に「見出しの段が範囲外」が一件入る
    def test_run_reports_problem_for_out_of_range_level(self):
        for level in (0, 7, 10, -1, 100):
            with self.subTest(level=level):
                result = wire.run({"level": level})
                self.assertEqual(result, {"ok": False, "problems": ["見出しの段が範囲外"]})

    # 範囲の境界: 0 は範囲外、1 と 6 は範囲内、7 は範囲外
    def test_run_boundary_values(self):
        self.assertFalse(wire.run({"level": 0})["ok"])
        self.assertTrue(wire.run({"level": 1})["ok"])
        self.assertTrue(wire.run({"level": 6})["ok"])
        self.assertFalse(wire.run({"level": 7})["ok"])

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（level）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、level が無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"heading": 1})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("1", 1.0, None, [1], b"1"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"level": bad})

    # bool は wire の型検査（int）を通るため、関数側の検査で TypeError になる
    def test_run_bool_level_raises_type_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run({"level": bad})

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
        params = {"level": 7}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_markdown_heading_check_op")


if __name__ == "__main__":
    unittest.main()
