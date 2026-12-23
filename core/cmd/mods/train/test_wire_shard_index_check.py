# wire_shard_index_check の試験（unittest）。正常系（範囲内・範囲外）、境界（index が 0 と total-1、total が 1）、必須キー欠落、型違い（bool・文字列・小数）、total が 1 未満、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_shard_index_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の index で ok が True になることを確かめる","範囲外の index で ok が False と「範囲外」になることを確かめる","index が 0 と total-1 の境界が範囲内になることを確かめる","必須キー（index・total）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数）に ValueError になることを確かめる","total が 1 未満の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると空の dict とみなされ、必須キーが無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_shard_index_check as wire


class TestWireShardIndexCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の index なら ok が True で problems は空の dict を返す
    def test_run_in_range_returns_ok(self):
        result = wire.run({"index": 2, "total": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: index が total 以上なら ok が False で「範囲外」を problems に入れる
    def test_run_index_at_total_is_out_of_range(self):
        result = wire.run({"index": 5, "total": 5})
        self.assertEqual(result, {"ok": False, "problems": ["範囲外"]})

    # 範囲外: index が負の数なら ok が False になる
    def test_run_negative_index_is_out_of_range(self):
        result = wire.run({"index": -1, "total": 3})
        self.assertEqual(result, {"ok": False, "problems": ["範囲外"]})

    # 境界: index が 0 と total-1 は範囲内になる
    def test_run_boundaries_are_in_range(self):
        for index in (0, 4):
            with self.subTest(index=index):
                result = wire.run({"index": index, "total": 5})
                self.assertTrue(result["ok"])

    # 境界: total が 1 で index が 0 なら範囲内になる
    def test_run_single_shard_is_in_range(self):
        result = wire.run({"index": 0, "total": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（index）が無い時は ValueError にする
    def test_run_missing_index_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total": 3})

    # 必須キー（total）が無い時は ValueError にする
    def test_run_missing_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"index": 1})

    # 型が違う時（bool）は ValueError にする（bool は整数として扱わない）
    def test_run_bool_slot_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"index": True, "total": 3})
        with self.assertRaises(ValueError):
            wire.run({"index": 0, "total": False})

    # 型が違う時（文字列・小数）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("1", 1.0, None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"index": bad, "total": 3})

    # total が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_total_below_one_raises_value_error(self):
        for total in (0, -2):
            with self.subTest(total=total):
                with self.assertRaises(ValueError):
                    wire.run({"index": 0, "total": total})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0, 3])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda index, total: True):
            out = wire.run({"index": 0, "total": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"index": 7, "total": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_shard_index_check_op")


if __name__ == "__main__":
    unittest.main()
