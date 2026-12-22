# wire_early_stop_check の試験（unittest）。正常系（改善なし・改善あり）、境界（件数が patience 以下）、範囲外（patience が 1 未満、損失が有限でない）、必須キー欠落、型違い（losses・patience、bool を含む）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_early_stop_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["改善が無い時に result が True になることを確かめる","改善がある時に result が False になることを確かめる","件数が patience 以下の時に False になることを確かめる","patience が 1 未満の時に neo 側の ValueError になることを確かめる","損失が有限でない時に neo 側の ValueError になることを確かめる","必須キー（losses・patience）が無い時に ValueError になることを確かめる","型が違う時（losses が list でない、patience が int でない、bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_early_stop_check as wire


class TestWireEarlyStopCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 直近の最小値が前の最小値以上なら改善なしとして True を result に入れる
    def test_run_reports_no_improvement_as_true(self):
        result = wire.run({"losses": [1, 2, 3, 4, 5], "patience": 2})
        self.assertEqual(result, {"result": True})

    # 正常系: 直近の最小値が前の最小値より小さければ改善ありとして False を返す
    def test_run_reports_improvement_as_false(self):
        result = wire.run({"losses": [3, 2, 1, 0], "patience": 2})
        self.assertEqual(result, {"result": False})

    # 境界: 件数が patience と同じなら比べる件が無いので False にする
    def test_run_length_equal_to_patience_is_false(self):
        result = wire.run({"losses": [1.0, 2.0], "patience": 2})
        self.assertEqual(result, {"result": False})

    # 境界: 直近の最小値と前の最小値が等しい時は改善なしとして True にする
    def test_run_equal_minimum_counts_as_no_improvement(self):
        result = wire.run({"losses": [2, 9, 2, 9], "patience": 2})
        self.assertEqual(result, {"result": True})

    # 範囲外: patience が 1 未満なら neo 側の ValueError がそのまま出る
    def test_run_patience_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"losses": [1, 2, 3], "patience": 0})

    # 範囲外: 損失に nan や inf があれば neo 側の ValueError がそのまま出る
    def test_run_non_finite_loss_raises_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"losses": [1.0, bad, 2.0], "patience": 1})

    # 省略: params を省略すると空の dict とみなされ、losses が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（losses）が無い時は ValueError にする
    def test_run_missing_losses_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"patience": 2})

    # 必須キー（patience）が無い時は ValueError にする
    def test_run_missing_patience_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"losses": [1, 2, 3]})

    # 型が違う時（losses が list でない）は ValueError にする
    def test_run_non_list_losses_raises_value_error(self):
        for bad in ((1, 2, 3), "123", None, 5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"losses": bad, "patience": 1})

    # 型が違う時（patience が int でない）は ValueError にする。bool・float・str を含む
    def test_run_non_int_patience_raises_value_error(self):
        for bad in (True, False, 2.0, "2", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"losses": [1, 2, 3], "patience": bad})

    # 型が違う時（損失の要素が数値でない）は neo 側の TypeError がそのまま出る
    def test_run_non_numeric_loss_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run({"losses": [1, "x", 3], "patience": 1})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"losses": [1, 2], "patience": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda losses, patience: True):
            out = wire.run({"losses": [1, 2, 3], "patience": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"losses": [1, 2, 3, 4], "patience": 2}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_early_stop_check_op")


if __name__ == "__main__":
    unittest.main()
