# wire_cmd_check の試験（unittest）。正常系（問題なし・問題あり）、境界（problems が空の ok）、範囲外・矛盾（ok と problems の食い違い）、必須キー欠落、型違い（result が dict でない・ok が bool でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_cmd_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無く ok が True の時に一行の「問題なし」になることを確かめる","問題がある時に問題の数だけの行になることを確かめる","ok と problems が食い違う時に neo 側の ValueError になることを確かめる","必須キー（result・ok・problems）が無い時に ValueError になることを確かめる","型が違う時（result が dict でない、ok が bool でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_cmd_check as wire


class TestWireCmdCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 問題が無く ok が True なら「検査: 問題なし」の一行を含む result を返す
    def test_run_returns_single_line_when_ok(self):
        result = wire.run({"result": {"ok": True, "problems": []}})
        self.assertEqual(result, {"result": ["検査: 問題なし"]})

    # 範囲外: 問題が一件あれば「検査: 問題: 説明」の一行になる
    def test_run_lists_one_line_per_problem(self):
        result = wire.run({"result": {"ok": False, "problems": ["見出しが無い"]}})
        self.assertEqual(result, {"result": ["検査: 問題: 見出しが無い"]})

    # 範囲外: 問題が複数あれば問題の数だけ行になり、順序は保たれる
    def test_run_keeps_order_of_multiple_problems(self):
        result = wire.run({"result": {"ok": False, "problems": ["a", "b", "c"]}})
        self.assertEqual(
            result,
            {"result": ["検査: 問題: a", "検査: 問題: b", "検査: 問題: c"]},
        )

    # 境界: 問題の説明が空の一覧で ok が False の時は矛盾として ValueError にする
    def test_run_ok_false_without_problems_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"result": {"ok": False, "problems": []}})

    # 範囲外: ok が True なのに問題がある時は矛盾として ValueError にする
    def test_run_ok_true_with_problems_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"result": {"ok": True, "problems": ["x"]}})

    # 範囲外: 問題の説明が空や改行を含む時は ValueError にする
    def test_run_invalid_problem_text_raises_value_error(self):
        for bad in ("", "  ", "a\nb"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"result": {"ok": False, "problems": [bad]}})

    # 省略: params を省略すると空の dict とみなされ、result が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（result）が無い時は ValueError にする
    def test_run_missing_result_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": {"ok": True, "problems": []}})

    # 必須キー（ok）が result に無い時は neo 側の ValueError がそのまま出る
    def test_run_missing_ok_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"result": {"problems": []}})

    # 必須キー（problems）が result に無い時は neo 側の ValueError がそのまま出る
    def test_run_missing_problems_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"result": {"ok": True}})

    # 型が違う時（result が dict でない）は ValueError にする
    def test_run_non_dict_result_raises_value_error(self):
        for bad in ("ok", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"result": bad})

    # 型が違う時（ok が bool でない）は neo 側の ValueError にする
    def test_run_non_bool_ok_raises_value_error(self):
        for bad in ("true", 1, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"result": {"ok": bad, "problems": []}})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"ok": True, "problems": []}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda result: True):
            out = wire.run({"result": {"ok": True, "problems": []}})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"result": {"ok": False, "problems": ["x"]}}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_cmd_check_op")


if __name__ == "__main__":
    unittest.main()
