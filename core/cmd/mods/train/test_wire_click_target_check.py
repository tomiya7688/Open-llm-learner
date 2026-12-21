# wire_click_target_check の試験（unittest）。正常系・範囲外（ちょうど 24、23、0、負の値）、必須キー欠落、型違い（str・float・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_click_target_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["一辺が 24 以上の時に ok になることを確かめる","一辺が 24 未満の時に ok が False になり problems に一件入ることを確かめる","24 ちょうどは ok になることを確かめる","23 は problems に入ることを確かめる","0 や負の値は neo 側で problems に入ることを確かめる（ValueError にはしない）","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_click_target_check as wire


class TestWireClickTargetCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 一辺が 24 以上の時は ok になり、problems は空になる
    def test_run_returns_ok_when_large_enough(self):
        result = wire.run({"size_px": 48})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 一辺が 24 未満の時は ok が False になり、「押しにくい（24px 未満）」が一件入る
    def test_run_reports_problem_when_too_small(self):
        result = wire.run({"size_px": 16})
        self.assertEqual(result, {"ok": False, "problems": ["押しにくい（24px 未満）"]})

    # 境界: 24 ちょうどは許容され ok になる
    def test_run_accepts_exact_minimum(self):
        result = wire.run({"size_px": 24})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 23 は未満なので problems に一件入る
    def test_run_reports_problem_just_below_minimum(self):
        result = wire.run({"size_px": 23})
        self.assertEqual(result, {"ok": False, "problems": ["押しにくい（24px 未満）"]})

    # 範囲外: 0 や負の値は neo 側で未満として problems に入る（ValueError にはしない）
    def test_run_zero_and_negative_report_problem(self):
        for size in (0, -1):
            with self.subTest(size=size):
                result = wire.run({"size_px": size})
                self.assertEqual(result, {"ok": False, "problems": ["押しにくい（24px 未満）"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（size_px）が無い時は ValueError にする
    def test_run_missing_size_px_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size": 48})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("24", 24.0, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"size_px": bad})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_px": True})
        with self.assertRaises(ValueError):
            wire.run({"size_px": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([24])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda size_px: True):
            result = wire.run({"size_px": 24})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"size_px": 16}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_click_target_check_op")


if __name__ == "__main__":
    unittest.main()
