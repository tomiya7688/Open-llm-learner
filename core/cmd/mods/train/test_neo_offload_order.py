# neo_offload_order の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_offload_order import eviction_order


# {"責務":{"EvictionOrderTest":"eviction_order の並び順と不正・空の入力を確かめる"},
#  "処理":["使う予定が無い層が先頭になることを確かめる","時刻の遅い順、同じ時刻は添字の小さい順になることを確かめる","空や不正な添字・時刻が正しく扱われることを確かめる"]}
class EvictionOrderTest(unittest.TestCase):
    # 正常: None を先頭にし、残りは時刻の遅い順、同じ時刻は添字の小さい順
    def test_none_first_then_latest_first(self):
        order = eviction_order({0: 5, 1: None, 2: 3, 3: 5})
        self.assertEqual(order, [1, 0, 3, 2])

    # 正常: 時刻がすべて異なる時は、時刻の遅い順
    def test_sorted_by_latest_use(self):
        self.assertEqual(eviction_order({0: 1, 1: 9, 2: 4}), [1, 2, 0])

    # 正常: すべて None の時は添字の小さい順
    def test_all_none_sorted_by_index(self):
        self.assertEqual(eviction_order({2: None, 0: None}), [0, 2])

    # 空: 空の辞書は空の配列
    def test_empty_dict_gives_empty_list(self):
        self.assertEqual(eviction_order({}), [])

    # 不正: 時刻が負なら ValueError
    def test_negative_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            eviction_order({0: -1})

    # 不正: 添字が負なら ValueError
    def test_negative_index_raises_value_error(self):
        with self.assertRaises(ValueError):
            eviction_order({-1: 3})

    # 不正: 時刻が整数でも None でもなければ TypeError（bool も含む）
    def test_wrong_step_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            eviction_order({0: "3"})
        with self.assertRaises(TypeError):
            eviction_order({0: True})

    # 不正: 辞書でなければ TypeError
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            eviction_order([(0, 3)])


if __name__ == "__main__":
    unittest.main()
