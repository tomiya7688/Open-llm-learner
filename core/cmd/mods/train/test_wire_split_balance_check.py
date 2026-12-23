# wire_split_balance_check の試験（unittest）。正常系（偏りなし・偏りあり）、境界（最大が最小の 3 倍ちょうど・3 倍超）、範囲外（空の一覧・1 未満の件数）、必須キー欠落、型違い（list でない counts・bool や float の要素）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_split_balance_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["偏りが無い時に ok が True で problems が空になることを確かめる","最大が最小の 3 倍ちょうどは ok、3 倍を超えると偏りになることを確かめる","空の一覧や 1 未満の件数は neo 側の ValueError になることを確かめる","必須キー（counts）が無い時に ValueError になることを確かめる","counts が list でない時や要素が int でない時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_split_balance_check as wire


class TestWireSplitBalanceCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数の差が小さければ ok が True で problems が空の辞書を返す
    def test_run_balanced_counts_is_ok(self):
        result = wire.run({"counts": [4, 5, 6]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 偏りがあれば ok が False で「偏りが大きい」を problems に入れる
    def test_run_unbalanced_counts_is_not_ok(self):
        result = wire.run({"counts": [1, 4]})
        self.assertEqual(result, {"ok": False, "problems": ["偏りが大きい"]})

    # 境界: 最大が最小の 3 倍ちょうどなら偏りとはしない（ok が True）
    def test_run_exactly_three_times_is_ok(self):
        result = wire.run({"counts": [1, 3]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数が一つだけなら最大と最小が同じなので ok が True
    def test_run_single_count_is_ok(self):
        result = wire.run({"counts": [7]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 一覧の中の最大と最小の比で判定し、途中の値は関係しない
    def test_run_uses_max_and_min_only(self):
        result = wire.run({"counts": [2, 3, 100, 2]})
        self.assertEqual(result, {"ok": False, "problems": ["偏りが大きい"]})

    # 範囲外: 空の一覧は neo 側の ValueError になる
    def test_run_empty_counts_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"counts": []})

    # 範囲外: 件数が 1 未満の要素は neo 側の ValueError になる
    def test_run_zero_count_raises_value_error(self):
        for bad in ([0, 1], [-1, 2]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"counts": bad})

    # 省略: params を省略すると空の dict とみなされ、counts が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（counts）が無い時は ValueError にする
    def test_run_missing_counts_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": [1, 2]})

    # 型違い: counts が list でない時は ValueError にする
    def test_run_non_list_counts_raises_value_error(self):
        for bad in ("1,2", (1, 2), None, 3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"counts": bad})

    # 型違い: 要素が bool の時は整数として扱わず ValueError にする
    def test_run_bool_element_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"counts": [True, 2]})

    # 型違い: 要素が float や文字列の時は ValueError にする
    def test_run_non_int_element_raises_value_error(self):
        for bad in ([1.0, 2], ["1", 2], [None]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"counts": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"counts": [1, 2]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda counts: True):
            out = wire.run({"counts": [1, 2]})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"counts": [1, 5]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_split_balance_check_op")


if __name__ == "__main__":
    unittest.main()
