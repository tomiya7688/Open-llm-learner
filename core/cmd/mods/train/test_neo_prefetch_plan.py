# neo_prefetch_plan の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_prefetch_plan import prefetch_plan


# {"責務":{"PrefetchPlanTest":"prefetch_plan の先読みの対応と、不正・空の入力を確かめる"},
#  "処理":["歩数 1 と 2 で、今の使用番号と先読みする層が正しく対応することを確かめる","列の範囲の外には計画が出ないことを確かめる","不正な歩数・型と空の列が正しく扱われることを確かめる"]}
class PrefetchPlanTest(unittest.TestCase):
    # 正常: 歩数 1 なら、次の使用の層を今の使用番号で先読みする
    def test_lookahead_one_prefetches_next_layer(self):
        result = prefetch_plan([3, 1, 4], lookahead=1)
        self.assertEqual(result, [
            {"at_step": 0, "prefetch": 1},
            {"at_step": 1, "prefetch": 4},
        ])

    # 正常: 歩数 2 なら、2 歩先の層を先読みする
    def test_lookahead_two_prefetches_two_steps_ahead(self):
        result = prefetch_plan([3, 1, 4, 1, 5], lookahead=2)
        self.assertEqual(result, [
            {"at_step": 0, "prefetch": 4},
            {"at_step": 1, "prefetch": 1},
            {"at_step": 2, "prefetch": 5},
        ])

    # 正常: 列の範囲の外（i + lookahead が長さ以上）の使用番号には、計画を出さない
    def test_no_plan_beyond_sequence_end(self):
        result = prefetch_plan([0, 1], lookahead=1)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["at_step"], 0)

    # 空: 列が空、または歩数が列の長さ以上なら空の配列
    def test_empty_or_too_long_lookahead_gives_empty_list(self):
        self.assertEqual(prefetch_plan([], lookahead=1), [])
        self.assertEqual(prefetch_plan([7, 8], lookahead=2), [])
        self.assertEqual(prefetch_plan([7, 8], lookahead=5), [])

    # 不正: 歩数が 0 以下なら ValueError
    def test_lookahead_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            prefetch_plan([1, 2], lookahead=0)
        with self.assertRaises(ValueError):
            prefetch_plan([1, 2], lookahead=-1)

    # 不正: 使用順が配列でない、または歩数が整数でなければ TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            prefetch_plan((1, 2), lookahead=1)
        with self.assertRaises(TypeError):
            prefetch_plan([1, 2], lookahead=1.0)
        with self.assertRaises(TypeError):
            prefetch_plan([1, 2], lookahead=True)


if __name__ == "__main__":
    unittest.main()
