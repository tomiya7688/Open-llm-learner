# wire_text_fit_check の試験（unittest）。収まる・超過の正常系、境界（幅と同じ長さ）、空文字、必須キー欠落、型違い（text・width、bool、float、str）、width が 1 未満、params の型違い（省略・list・None）、非 dict の結果の包み、dict の結果の素通し、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_text_fit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["幅に収まる時に ok が True で problems が空になることを確かめる","幅を超える時に ok が False で「幅を超過」が入ることを確かめる","幅と同じ長さは収まるとみなされることを確かめる","空文字は幅に関係なく収まることを確かめる","必須キー（text・width）が無い時に ValueError になることを確かめる","型が違う時（text が str でない、width が int でない、bool）に ValueError になることを確かめる","width が 1 未満の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","関数の戻り値が dict の時はそのまま返ることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_text_fit_check as wire


class TestWireTextFitCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 幅に収まれば ok が True で problems が空になる
    def test_run_fits_within_width(self):
        result = wire.run({"text": "abc", "width": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 幅を超えれば ok が False で「幅を超過」が入る
    def test_run_reports_overflow(self):
        result = wire.run({"text": "abcdef", "width": 3})
        self.assertEqual(result, {"ok": False, "problems": ["幅を超過"]})

    # 境界: 文字数が幅と同じなら収まるとみなす
    def test_run_equal_length_fits(self):
        result = wire.run({"text": "abc", "width": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 幅を一文字だけ超えると超過になる
    def test_run_one_over_boundary_overflows(self):
        result = wire.run({"text": "abcd", "width": 3})
        self.assertFalse(result["ok"])

    # 境界: 空文字は幅 1 でも収まる
    def test_run_empty_text_fits(self):
        result = wire.run({"text": "", "width": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 日本語も文字数（len）で数える
    def test_run_counts_characters_not_bytes(self):
        result = wire.run({"text": "あいう", "width": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、text が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": 3})

    # 必須キー（width）が無い時は ValueError にする
    def test_run_missing_width_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"text": "abc"})

    # 型が違う時（text が str でない）は ValueError にする
    def test_run_non_str_text_raises_value_error(self):
        for bad in (123, None, ["a"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad, "width": 3})

    # 型が違う時（width が int でない）は ValueError にする（float と str を含む）
    def test_run_non_int_width_raises_value_error(self):
        for bad in (3.0, "3", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "abc", "width": bad})

    # bool は int として扱わないので、width が True や False の時は ValueError にする
    def test_run_bool_width_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "abc", "width": bad})

    # 範囲外: width が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_width_below_one_raises_value_error(self):
        for bad in (0, -1):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": "abc", "width": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"text": "abc", "width": 3}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda text, width: True):
            out = wire.run({"text": "abc", "width": 3})
        self.assertEqual(out, {"result": True})

    # 戻り値が dict の時はそのまま返す（neo の戻り値を差し替えて確かめる）
    def test_run_passes_dict_result_through(self):
        expected = {"ok": True, "problems": [], "extra": 1}
        with mock.patch.object(wire, "_TARGET", lambda text, width: expected):
            out = wire.run({"text": "abc", "width": 3})
        self.assertIs(out, expected)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"text": "abcdef", "width": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_text_fit_check_op")


if __name__ == "__main__":
    unittest.main()
