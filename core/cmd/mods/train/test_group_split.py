#!/usr/bin/env python3
# 班分けの表の試験: 全員が一つの班に入ること、班の人数の差が一以下であること、同じ種で同じ結果になること、不正な入力の拒否を確かめる。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import group_split  # noqa: E402


class GroupSplitTest(unittest.TestCase):
    # {"責務":{"GroupSplitTest":"split_groups の振る舞いを確かめる"},"処理":["全員が一つの班に入り、人数の差が一以下になることを確かめる","同じ種で同じ結果になることを確かめる","不正な入力が ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_everyone_in_one_group_and_sizes_differ_by_at_most_one(self):
        # {"責務":{"test_everyone_in_one_group_and_sizes_differ_by_at_most_one":"全員が一つの班に入り、班の人数の差が一以下になることを確かめる"},"処理":["人数が割り切れない場合を含む複数の人数で分ける","全員が一度ずつ現れることを確かめる","班の人数の差が一以下で、班の人数が size 以下であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        for count in range(1, 30):
            for size in range(1, 8):
                names = ["人%02d" % i for i in range(count)]
                with self.subTest(count=count, size=size):
                    groups = group_split.split_groups(names, size, 7)
                    flat = [name for group in groups for name in group]
                    self.assertEqual(sorted(flat), sorted(names))
                    sizes = [len(group) for group in groups]
                    self.assertLessEqual(max(sizes) - min(sizes), 1)
                    self.assertLessEqual(max(sizes), size)

    def test_same_seed_same_result(self):
        # {"責務":{"test_same_seed_same_result":"同じ入力と同じ種で同じ班分けになることを確かめる"},"処理":["同じ入力を二回渡す","結果が等しいことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        names = ["あ", "い", "う", "え", "お"]
        self.assertEqual(
            group_split.split_groups(names, 2, 42),
            group_split.split_groups(names, 2, 42),
        )

    def test_empty_names_return_empty(self):
        # {"責務":{"test_empty_names_return_empty":"名前が無いときは空の班の一覧を返すことを確かめる"},"処理":["空の一覧を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(group_split.split_groups([], 3, 1), [])

    def test_invalid_inputs_raise_value_error(self):
        # {"責務":{"test_invalid_inputs_raise_value_error":"不正な名前・人数・種が ValueError になることを確かめる"},"処理":["重複・空の名前・文字列でない名前を拒否する","人数 0・負・bool を拒否する","種が整数でない場合を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        cases = [
            (["あ", "あ"], 2, 1),
            (["あ", ""], 2, 1),
            (["あ", 3], 2, 1),
            (["あ"], 0, 1),
            (["あ"], -1, 1),
            (["あ"], True, 1),
            (["あ"], 2, 1.5),
            (["あ"], 2, None),
        ]
        for names, size, seed in cases:
            with self.subTest(names=names, size=size, seed=seed):
                with self.assertRaises(ValueError):
                    group_split.split_groups(names, size, seed)


if __name__ == "__main__":
    unittest.main()
