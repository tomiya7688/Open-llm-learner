import unittest

from neo_prune_candidate_pick import neo_prune_candidate_pick


class TestNeoPruneCandidatePick(unittest.TestCase):
    # 正常系: 新しい keep 件を残し、残りの古い番号を昇順で返す
    def test_pick_oldest(self):
        self.assertEqual(neo_prune_candidate_pick([300, 100, 200, 400], 2), [100, 200])

    # 正常系: 件数が足りていれば空のリスト（同数を含む）
    def test_enough_items(self):
        self.assertEqual(neo_prune_candidate_pick([1, 2], 2), [])
        self.assertEqual(neo_prune_candidate_pick([5], 3), [])

    # 正常系: 入力の一覧を書き換えない
    def test_input_not_changed(self):
        steps = [3, 1, 2]
        neo_prune_candidate_pick(steps, 1)
        self.assertEqual(steps, [3, 1, 2])

    # 異常系: 一覧が list でない、要素や keep が int でない（bool を含む）は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_prune_candidate_pick((1, 2), 1)
        with self.assertRaises(TypeError):
            neo_prune_candidate_pick([1, True], 1)
        with self.assertRaises(TypeError):
            neo_prune_candidate_pick([1, 2], True)
        with self.assertRaises(TypeError):
            neo_prune_candidate_pick([1, 2], 1.0)

    # 異常系: 空の一覧、keep が 1 未満は ValueError
    def test_range_error(self):
        with self.assertRaises(ValueError):
            neo_prune_candidate_pick([], 1)
        with self.assertRaises(ValueError):
            neo_prune_candidate_pick([1], 0)


if __name__ == "__main__":
    unittest.main()
