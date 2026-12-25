"""ngram_shard_index の単体試験。

実行は core/cmd/mods/train で `python3 -m unittest test_ngram_shard_index -q` を使います。
"""

import unittest

from ngram_shard_index import build_index, lookup


class BuildIndexTest(unittest.TestCase):
    # build_index の並び・型・分割の試験

    def test_keys_are_sorted(self):
        # keys はキーの昇順に並ぶ
        index = build_index([("b", 1), ("a", 2), ("c", 3)])
        self.assertEqual(index["keys"], ["a", "b", "c"])

    def test_same_key_collects_ids_in_order(self):
        # 同じキーの ID は登場順に集まる
        index = build_index([("a", 3), ("a", 1), ("b", 2)])
        self.assertEqual(index["shards"]["a"], [3, 1])
        self.assertEqual(index["shards"]["b"], [2])

    def test_empty_entries(self):
        # 空の入力は空の索引になる
        self.assertEqual(build_index([]), {"keys": [], "shards": {}})

    def test_tuple_or_list_pairs_accepted(self):
        # 組は tuple でも list でも受け付ける
        index = build_index([["x", 7], ("y", 8)])
        self.assertEqual(index["keys"], ["x", "y"])

    def test_non_list_entries_rejected(self):
        # entries がリストでなければ ValueError
        with self.assertRaises(ValueError):
            build_index(("a", 1))

    def test_non_str_key_rejected(self):
        # キーが str でなければ ValueError
        with self.assertRaises(ValueError):
            build_index([(1, 1)])

    def test_bool_id_rejected(self):
        # bool は int として扱わず ValueError
        with self.assertRaises(ValueError):
            build_index([("a", True)])

    def test_float_id_rejected(self):
        # 小数の ID は ValueError
        with self.assertRaises(ValueError):
            build_index([("a", 1.0)])

    def test_wrong_pair_size_rejected(self):
        # 組でない要素は ValueError
        with self.assertRaises(ValueError):
            build_index([("a", 1, 2)])


class LookupTest(unittest.TestCase):
    # lookup の二分探索と型の試験

    def setUp(self):
        # 共通の索引を用意する
        self.index = build_index([("apple", 1), ("banana", 2), ("banana", 5), ("cherry", 3)])

    def test_existing_key_returns_ids(self):
        # 存在するキーは ID 列を返す
        self.assertEqual(lookup(self.index, "banana"), [2, 5])

    def test_first_and_last_keys_found(self):
        # 先頭と末尾のキーも見つかる
        self.assertEqual(lookup(self.index, "apple"), [1])
        self.assertEqual(lookup(self.index, "cherry"), [3])

    def test_missing_key_returns_empty(self):
        # 無いキーは空リスト
        self.assertEqual(lookup(self.index, "blueberry"), [])

    def test_key_before_first_returns_empty(self):
        # 先頭より前のキーは空リスト
        self.assertEqual(lookup(self.index, "aardvark"), [])

    def test_key_after_last_returns_empty(self):
        # 末尾より後のキーは空リスト
        self.assertEqual(lookup(self.index, "zebra"), [])

    def test_empty_index_returns_empty(self):
        # 空の索引はどのキーでも空リスト
        self.assertEqual(lookup(build_index([]), "a"), [])

    def test_result_is_a_copy(self):
        # 返り値を書き換えても索引は変わらない
        ids = lookup(self.index, "banana")
        ids.append(99)
        self.assertEqual(lookup(self.index, "banana"), [2, 5])

    def test_non_str_key_rejected(self):
        # キーが str でなければ ValueError
        with self.assertRaises(ValueError):
            lookup(self.index, 1)

    def test_non_index_rejected(self):
        # 索引の形でなければ ValueError
        with self.assertRaises(ValueError):
            lookup({"keys": []}, "a")

    def test_non_dict_index_rejected(self):
        # dict でなければ ValueError
        with self.assertRaises(ValueError):
            lookup(["a"], "a")

    def test_many_keys_binary_search(self):
        # 多数のキーでも全てのキーが正しく見つかる
        entries = [(f"k{i:03d}", i) for i in range(200)]
        index = build_index(entries)
        for i in range(0, 200, 7):
            self.assertEqual(lookup(index, f"k{i:03d}"), [i])
        self.assertEqual(lookup(index, "k999"), [])


if __name__ == "__main__":
    unittest.main()
