# 番号の検査と採番（serial_numbers.py）の試験（U3606）。重複・欠番・次の空き番号と、形の不正の拒否を確かめる。
import unittest

import serial_numbers


# {"責務":{"CheckSerialsTest":"重複と欠番の検出、接頭辞ごとの扱い、形の不正の拒否を確かめる"}}
class CheckSerialsTest(unittest.TestCase):

    # {"責務":{"test_no_problem":"連番で重複が無い時、重複も欠番も空になることを確かめる"}}
    def test_no_problem(self):
        out = serial_numbers.check_serials(["A-0001", "A-0002", "A-0003"])
        self.assertEqual(out, {"duplicates": [], "gaps": []})

    # {"責務":{"test_duplicates":"同じ番号が二度以上出た時、一度だけ重複として返ることを確かめる"}}
    def test_duplicates(self):
        out = serial_numbers.check_serials(["A-0001", "A-0002", "A-0002", "A-0002", "A-0003"])
        self.assertEqual(out["duplicates"], ["A-0002"])
        self.assertEqual(out["gaps"], [])

    # {"責務":{"test_gaps":"最小から最大の間の無い番号が、桁を揃えて昇順に返ることを確かめる"}}
    def test_gaps(self):
        out = serial_numbers.check_serials(["A-0001", "A-0004", "A-0007"])
        self.assertEqual(out["gaps"], ["A-0002", "A-0003", "A-0005", "A-0006"])

    # {"責務":{"test_same_number_different_zero_padding":"\"A-0012\" と \"A-12\" は同じ番号として重複になることを確かめる"}}
    def test_same_number_different_zero_padding(self):
        out = serial_numbers.check_serials(["A-0012", "A-12"])
        self.assertEqual(out["duplicates"], ["A-0012"])

    # {"責務":{"test_prefixes_are_separate":"接頭辞が違えば、同じ数字でも重複にも欠番にもならないことを確かめる"}}
    def test_prefixes_are_separate(self):
        out = serial_numbers.check_serials(["A-0001", "B-0001", "A-0002", "B-0003"])
        self.assertEqual(out["duplicates"], [])
        self.assertEqual(out["gaps"], ["B-0002"])

    # {"責務":{"test_empty":"空の列は重複も欠番も無いことを確かめる"}}
    def test_empty(self):
        self.assertEqual(serial_numbers.check_serials([]), {"duplicates": [], "gaps": []})

    # {"責務":{"test_tuple_accepted":"tuple も受け付けることを確かめる"}}
    def test_tuple_accepted(self):
        out = serial_numbers.check_serials(("A-0001", "A-0003"))
        self.assertEqual(out["gaps"], ["A-0002"])

    # {"責務":{"test_input_not_modified":"引数の list を書き換えないことを確かめる"}}
    def test_input_not_modified(self):
        items = ["A-0002", "A-0001"]
        serial_numbers.check_serials(items)
        self.assertEqual(items, ["A-0002", "A-0001"])

    # {"責務":{"test_bad_shapes_rejected":"接頭辞が無い・数字が無い・記号が混じる番号を ValueError で拒否することを確かめる"}}
    def test_bad_shapes_rejected(self):
        for bad in ["0012", "A-", "A-00x2", "", "A 0012", "A-0012\n", "A-１２"]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    serial_numbers.check_serials(["A-0001", bad])

    # {"責務":{"test_non_string_rejected":"番号が文字列でない時と、列が list・tuple でない時に ValueError になることを確かめる"}}
    def test_non_string_rejected(self):
        with self.assertRaises(ValueError):
            serial_numbers.check_serials([1, 2])
        with self.assertRaises(ValueError):
            serial_numbers.check_serials("A-0001")


# {"責務":{"NextFreeTest":"次の空き番号の作り方（欠番を先に埋める、ゼロ埋め、桁の超過）と、拒否の条件を確かめる"}}
class NextFreeTest(unittest.TestCase):

    # {"責務":{"test_fills_first_gap":"欠番があれば、最初の欠番を返すことを確かめる"}}
    def test_fills_first_gap(self):
        self.assertEqual(serial_numbers.next_free(["A-0001", "A-0003"], 4), "A-0002")

    # {"責務":{"test_after_max":"連番なら、最大の次の番号を返すことを確かめる"}}
    def test_after_max(self):
        self.assertEqual(serial_numbers.next_free(["A-0001", "A-0002"], 4), "A-0003")

    # {"責務":{"test_zero_padded":"指定した桁数にゼロ埋めされることを確かめる"}}
    def test_zero_padded(self):
        self.assertEqual(serial_numbers.next_free(["A-1"], 3), "A-002")

    # {"責務":{"test_width_exceeded_keeps_digits":"桁が width を超える時は、超えた桁のまま返すことを確かめる"}}
    def test_width_exceeded_keeps_digits(self):
        items = [f"A-{n}" for n in range(1, 10)]
        self.assertEqual(serial_numbers.next_free(items, 1), "A-10")

    # {"責務":{"test_empty_rejected":"空の列は接頭辞が決まらないので ValueError になることを確かめる"}}
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            serial_numbers.next_free([], 4)

    # {"責務":{"test_mixed_prefix_rejected":"接頭辞が複数ある時は ValueError になることを確かめる"}}
    def test_mixed_prefix_rejected(self):
        with self.assertRaises(ValueError):
            serial_numbers.next_free(["A-0001", "B-0001"], 4)

    # {"責務":{"test_bad_width_rejected":"width が 1 未満、bool、int でない時は ValueError になることを確かめる"}}
    def test_bad_width_rejected(self):
        for w in [0, -1, True, 2.0, "4"]:
            with self.subTest(width=w):
                with self.assertRaises(ValueError):
                    serial_numbers.next_free(["A-0001"], w)

    # {"責務":{"test_bad_shape_rejected":"形の合わない番号があれば ValueError になることを確かめる"}}
    def test_bad_shape_rejected(self):
        with self.assertRaises(ValueError):
            serial_numbers.next_free(["A-0001", "0002"], 4)


if __name__ == "__main__":
    unittest.main()
