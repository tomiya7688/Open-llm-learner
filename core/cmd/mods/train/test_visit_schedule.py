"""visit_schedule の試験（P912）。標準ライブラリの unittest のみを使う。"""

import unittest

from visit_schedule import arrange_visits, find_conflicts, gaps


class ArrangeVisitsTest(unittest.TestCase):
    # 開始時刻の昇順に並ぶことを確かめる。
    def test_sorts_by_start_and_keeps_stable_order(self):
        visits = [
            {"name": "B", "start": 600, "end": 620},
            {"name": "A", "start": 540, "end": 560},
            {"name": "C", "start": 600, "end": 610},
        ]
        result = arrange_visits(visits)
        self.assertEqual([v["name"] for v in result], ["A", "B", "C"])
        self.assertEqual(result[0], {"name": "A", "start": 540, "end": 560})


class GapsTest(unittest.TestCase):
    # 隣り合う訪問の間の空き時間が分で求まることを確かめる。
    def test_gap_in_minutes(self):
        visits = [
            {"name": "A", "start": 540, "end": 560},
            {"name": "B", "start": 600, "end": 620},
        ]
        self.assertEqual(
            gaps(visits),
            [{"from": "A", "to": "B", "minutes": 40}],
        )

    # 端が接する訪問は、空き時間 0 の組を返さず、重なりにもならないことを確かめる。
    def test_touching_visits_no_conflict_and_no_zero_gap(self):
        visits = [
            {"name": "A", "start": 540, "end": 600},
            {"name": "B", "start": 600, "end": 620},
        ]
        self.assertEqual(find_conflicts(visits), [])
        self.assertEqual(gaps(visits), [])


class FindConflictsTest(unittest.TestCase):
    # 重なった分数が正しく求まることを確かめる。
    def test_overlap_with_minutes(self):
        visits = [
            {"name": "A", "start": 540, "end": 600},
            {"name": "B", "start": 570, "end": 630},
        ]
        self.assertEqual(
            find_conflicts(visits),
            [{"a": "A", "b": "B", "minutes": 30}],
        )
        # 重なった訪問どうしは空き時間も出さないことを確かめる。
        self.assertEqual(gaps(visits), [])

    # 重なりが無ければ空の一覧になることを確かめる。
    def test_no_overlaps(self):
        visits = [
            {"name": "A", "start": 540, "end": 560},
            {"name": "B", "start": 600, "end": 620},
            {"name": "C", "start": 700, "end": 710},
        ]
        self.assertEqual(find_conflicts(visits), [])


class ValidationTest(unittest.TestCase):
    # list でない入力は TypeError になることを確かめる。
    def test_type_error_when_not_list(self):
        with self.assertRaises(TypeError):
            arrange_visits({"name": "A", "start": 0, "end": 10})

    # 要素が dict でない場合も TypeError になることを確かめる。
    def test_type_error_when_item_not_dict(self):
        with self.assertRaises(TypeError):
            find_conflicts([("A", 0, 10)])

    # start >= end は ValueError になることを確かめる。
    def test_start_not_before_end_raises(self):
        with self.assertRaises(ValueError):
            gaps([{"name": "A", "start": 600, "end": 600}])

    # 空の一覧は ValueError になることを確かめる。
    def test_empty_list_raises(self):
        with self.assertRaises(ValueError):
            arrange_visits([])

    # 真偽値や範囲外の時刻、空の名前は ValueError になることを確かめる。
    def test_bad_values_raise(self):
        bad_cases = [
            [{"name": "A", "start": True, "end": 10}],
            [{"name": "A", "start": 0, "end": 1440}],
            [{"name": "", "start": 0, "end": 10}],
            [{"name": "A", "start": 0}],
        ]
        for visits in bad_cases:
            with self.subTest(visits=visits):
                with self.assertRaises(ValueError):
                    arrange_visits(visits)


if __name__ == "__main__":
    unittest.main()
