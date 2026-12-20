# reservoir_sample（経験再生の貯水池抽出）の単体試験。
# 容量内・容量超過・再現性・入力の非変更・エラー系を確かめる。外部への通信は行わない。
# {"責務":{"module":"reservoir_sample の振る舞いを unittest で確かめる"},
#  "処理":["容量内と容量超過の長さと中身を確かめる","同じ seed の再現性と、入力の非変更を確かめる","不正な引数が ValueError になることを確かめる"]}
import unittest

from replay_reservoir import reservoir_sample


# {"責務":{"ReservoirSampleTest":"reservoir_sample の試験をまとめる"},
#  "処理":["各試験メソッドは独立した入力で reservoir_sample を呼ぶ"]}
class ReservoirSampleTest(unittest.TestCase):

    # 容量以下の入力は全件を、入力と同じ要素の集合として返す
    def test_within_capacity_returns_all_items(self):
        items = [1, 2, 3]
        result = reservoir_sample(items, capacity=5, seed=0)
        self.assertEqual(len(result), 3)
        self.assertEqual(sorted(result), [1, 2, 3])

    # 容量を超える入力は、容量ちょうどの長さで、入力の要素だけからなる
    def test_over_capacity_returns_capacity_length_from_items(self):
        items = list(range(100))
        result = reservoir_sample(items, capacity=10, seed=42)
        self.assertEqual(len(result), 10)
        self.assertEqual(len(set(result)), 10)
        for value in result:
            self.assertIn(value, items)

    # 同じ seed と同じ入力なら、必ず同じ結果になる
    def test_same_seed_gives_same_result(self):
        items = list(range(50))
        first = reservoir_sample(items, capacity=7, seed=123)
        second = reservoir_sample(items, capacity=7, seed=123)
        self.assertEqual(first, second)

    # 入力の list は変更されず、戻り値は新しいリストである
    def test_input_list_is_not_modified(self):
        items = list(range(20))
        original = list(items)
        result = reservoir_sample(items, capacity=5, seed=1)
        self.assertEqual(items, original)
        self.assertIsNot(result, items)

    # 空の入力は、空のリストを返す
    def test_empty_items_returns_empty_list(self):
        self.assertEqual(reservoir_sample([], capacity=3, seed=0), [])

    # 容量が int でない・bool・0 以下の時は ValueError
    def test_invalid_capacity_raises_value_error(self):
        for bad in [0, -1, 2.0, "3", None, True, False]:
            with self.subTest(capacity=bad):
                with self.assertRaises(ValueError):
                    reservoir_sample([1, 2, 3], capacity=bad, seed=0)

    # seed が int でない時は ValueError
    def test_invalid_seed_raises_value_error(self):
        for bad in [1.5, "1", None, True]:
            with self.subTest(seed=bad):
                with self.assertRaises(ValueError):
                    reservoir_sample([1, 2, 3], capacity=2, seed=bad)

    # items が list でない時は ValueError
    def test_non_list_items_raises_value_error(self):
        for bad in [(1, 2, 3), "abc", {1: 2}, None]:
            with self.subTest(items=bad):
                with self.assertRaises(ValueError):
                    reservoir_sample(bad, capacity=2, seed=0)


if __name__ == "__main__":
    unittest.main()
