# neo_checkpoint_keep の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"チェックポイントの残す・捨てるの判定、最新 1 件の保護、不正な入力の拒否を試験する"}}
import unittest

from neo_checkpoint_keep import keep_checkpoints


class KeepCheckpointsTest(unittest.TestCase):
    # {"責務":{"KeepCheckpointsTest":"keep_checkpoints の件数・容量による判定と、拒否する入力を試験する"}}

    # 試験名: 件数の上限を超えるものは、古いものから捨てる
    def test_count_limit_drops_oldest(self):
        # 容量には余裕があるので、件数の上限 2 だけで 10 が捨てられる
        items = [{"step": 10, "bytes": 100}, {"step": 20, "bytes": 100}, {"step": 30, "bytes": 100}]
        result = keep_checkpoints(items, 2, 1000)
        self.assertEqual(result, {"keep": [20, 30], "drop": [10]})

    # 試験名: 合計容量の上限を超えるものは捨てる
    def test_byte_limit_drops_over_budget(self):
        # 最新の 30 の 100 バイトだけが 150 以内に収まる
        items = [{"step": 10, "bytes": 100}, {"step": 20, "bytes": 100}, {"step": 30, "bytes": 100}]
        result = keep_checkpoints(items, 5, 150)
        self.assertEqual(result, {"keep": [30], "drop": [10, 20]})

    # 試験名: 最新の 1 件は、容量を超えても必ず残る
    def test_newest_is_kept_even_if_over_bytes(self):
        # 最新の 5 は 500 バイトで上限 10 を超えるが、残る
        items = [{"step": 5, "bytes": 500}, {"step": 3, "bytes": 5}]
        result = keep_checkpoints(items, 3, 10)
        self.assertEqual(result, {"keep": [5], "drop": [3]})

    # 試験名: 容量に入らないものは飛ばし、後ろの小さい古いものは残す
    def test_skips_large_item_and_keeps_smaller_older_one(self):
        # 20 は 100 + 300 で上限 160 を超えるので飛ばし、10 は 100 + 50 で入る
        items = [{"step": 30, "bytes": 100}, {"step": 20, "bytes": 300}, {"step": 10, "bytes": 50}]
        result = keep_checkpoints(items, 5, 160)
        self.assertEqual(result, {"keep": [10, 30], "drop": [20]})

    # 試験名: 件数の上限が 1 なら、最新の 1 件だけが残る
    def test_max_count_one_keeps_newest_only(self):
        items = [{"step": 1, "bytes": 1}, {"step": 2, "bytes": 1}]
        result = keep_checkpoints(items, 1, 100)
        self.assertEqual(result, {"keep": [2], "drop": [1]})

    # 試験名: 空の一覧なら、残すものも捨てるものも無い
    def test_empty_list(self):
        self.assertEqual(keep_checkpoints([], 2, 100), {"keep": [], "drop": []})

    # 試験名: 不正な値（件数 0、容量の負、step の負、step の重複、必要な項目の欠け）は ValueError になる
    def test_invalid_values_raise_value_error(self):
        items = [{"step": 1, "bytes": 1}]
        with self.assertRaises(ValueError):
            keep_checkpoints(items, 0, 10)
        with self.assertRaises(ValueError):
            keep_checkpoints(items, 1, -1)
        with self.assertRaises(ValueError):
            keep_checkpoints([{"step": -1, "bytes": 1}], 1, 10)
        with self.assertRaises(ValueError):
            keep_checkpoints([{"step": 1, "bytes": 1}, {"step": 1, "bytes": 2}], 2, 10)
        with self.assertRaises(ValueError):
            keep_checkpoints([{"step": 1}], 1, 10)

    # 試験名: 型が違う入力（一覧でない、辞書でない項目、文字列の値、bool の件数）は TypeError になる
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            keep_checkpoints({"step": 1, "bytes": 1}, 1, 10)
        with self.assertRaises(TypeError):
            keep_checkpoints([[1, 1]], 1, 10)
        with self.assertRaises(TypeError):
            keep_checkpoints([{"step": "1", "bytes": 1}], 1, 10)
        with self.assertRaises(TypeError):
            keep_checkpoints([{"step": 1, "bytes": 1}], True, 10)


if __name__ == "__main__":
    unittest.main()
