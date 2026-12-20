"""proofread_rule_priority の試験。標準ライブラリの unittest だけを使う。"""

import unittest

from proofread_rule_priority import resolve_proofread_rules


def _m(start, end, priority, rule):
    # 試験用の候補辞書を作る
    return {"start": start, "end": end, "priority": priority, "rule": rule}


class ResolveProofreadRulesTest(unittest.TestCase):
    # 空の列を渡すと、空の列が返ることを確かめる
    def test_empty_input_returns_empty_list(self):
        self.assertEqual(resolve_proofread_rules([]), [])

    # 重ならない候補は、すべてそのまま start の昇順で返ることを確かめる
    def test_non_overlapping_all_kept_sorted_by_start(self):
        matches = [_m(5, 7, 1, "b"), _m(0, 2, 1, "a"), _m(3, 4, 1, "c")]
        self.assertEqual(
            resolve_proofread_rules(matches),
            [_m(0, 2, 1, "a"), _m(3, 4, 1, "c"), _m(5, 7, 1, "b")],
        )

    # 隣接する範囲（半開区間で端が接するだけ）は重ならないとして両方残ることを確かめる
    def test_adjacent_ranges_do_not_overlap(self):
        matches = [_m(0, 3, 1, "a"), _m(3, 6, 1, "b")]
        self.assertEqual(resolve_proofread_rules(matches), [_m(0, 3, 1, "a"), _m(3, 6, 1, "b")])

    # 重なる場合は優先度の大きい方だけが残ることを確かめる
    def test_higher_priority_wins_on_overlap(self):
        matches = [_m(0, 5, 1, "low"), _m(2, 4, 9, "high")]
        self.assertEqual(resolve_proofread_rules(matches), [_m(2, 4, 9, "high")])

    # 同じ優先度で重なる場合は、入力で先に書かれた方が残ることを確かめる
    def test_same_priority_keeps_earlier_in_input(self):
        matches = [_m(1, 4, 5, "first"), _m(0, 3, 5, "second")]
        self.assertEqual(resolve_proofread_rules(matches), [_m(1, 4, 5, "first")])

    # 優先度の高い候補が、低い候補と重なる候補を両方消す場合も順に判定されることを確かめる
    def test_chain_overlap_keeps_high_priority_and_non_conflicting(self):
        # A[0,4) p1 は B[3,7) p5 と重なり、B は後の C[6,9) p3 と重なる
        matches = [_m(0, 4, 1, "A"), _m(3, 7, 5, "B"), _m(6, 9, 3, "C")]
        # B が最優先で残り、A は B と重なるので消え、C は B と重なるので消える
        self.assertEqual(resolve_proofread_rules(matches), [_m(3, 7, 5, "B")])

    # 優先度の高い候補の両側に、交わらない低い候補が残ることを確かめる
    def test_low_priority_kept_when_it_does_not_conflict(self):
        matches = [_m(0, 2, 2, "L1"), _m(2, 4, 9, "H"), _m(4, 6, 2, "L2")]
        self.assertEqual(
            resolve_proofread_rules(matches),
            [_m(0, 2, 2, "L1"), _m(2, 4, 9, "H"), _m(4, 6, 2, "L2")],
        )

    # 同じ範囲で優先度が違う場合は、大きい方が残ることを確かめる
    def test_identical_range_picks_higher_priority(self):
        matches = [_m(2, 5, 1, "x"), _m(2, 5, 3, "y")]
        self.assertEqual(resolve_proofread_rules(matches), [_m(2, 5, 3, "y")])

    # 空の範囲（start == end）は、どの範囲とも交わらないので常に残ることを確かめる
    def test_empty_range_never_conflicts(self):
        matches = [_m(3, 3, 0, "empty"), _m(0, 10, 9, "wide")]
        self.assertEqual(
            resolve_proofread_rules(matches),
            [_m(0, 10, 9, "wide"), _m(3, 3, 0, "empty")],
        )

    # 出力の要素が入力の辞書の複製であり、入力が変更されないことを確かめる
    def test_input_not_mutated_and_output_is_copy(self):
        first = _m(0, 2, 1, "a")
        matches = [first]
        result = resolve_proofread_rules(matches)
        result[0]["rule"] = "changed"
        self.assertEqual(first, _m(0, 2, 1, "a"))
        self.assertEqual(matches, [_m(0, 2, 1, "a")])

    # start が end より大きい要素は ValueError になることを確かめる
    def test_start_greater_than_end_raises(self):
        with self.assertRaises(ValueError):
            resolve_proofread_rules([_m(5, 2, 1, "bad")])

    # start が負の要素は ValueError になることを確かめる
    def test_negative_start_raises(self):
        with self.assertRaises(ValueError):
            resolve_proofread_rules([_m(-1, 2, 1, "bad")])

    # 必要な key が欠けた要素は ValueError になることを確かめる
    def test_missing_key_raises(self):
        for key in ("start", "end", "priority", "rule"):
            element = _m(0, 2, 1, "a")
            del element[key]
            with self.subTest(missing=key):
                with self.assertRaises(ValueError):
                    resolve_proofread_rules([element])

    # 整数でない priority や bool の値は ValueError になることを確かめる
    def test_wrong_type_raises(self):
        with self.assertRaises(ValueError):
            resolve_proofread_rules([_m(0, 2, "1", "a")])
        with self.assertRaises(ValueError):
            resolve_proofread_rules([_m(0, 2, True, "a")])

    # 不正な要素が一つでもあれば、正しい要素があっても例外になることを確かめる
    def test_invalid_element_anywhere_raises(self):
        with self.assertRaises(ValueError):
            resolve_proofread_rules([_m(0, 2, 1, "ok"), _m(4, 1, 1, "bad")])


if __name__ == "__main__":
    unittest.main()
