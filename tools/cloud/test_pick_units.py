#!/usr/bin/env python3
# 作業候補の選定（pick_units.py）の試験。候補が足りない時、列の数の誤り、順番どおりの選定を確かめる。
# {"責務":{"PickUnitsTest":"候補の選定の振る舞いを確かめる"},
#  "処理":["候補が目安に足りない時、合計が目安の80%を下回ることを確かめる","列の数が違う TSV を拒否することを確かめる","順番どおりに選ぶことを確かめる"]}
import tempfile
import unittest
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pick_units  # noqa: E402


def write_tsv(rows):
    f = tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8")
    f.write("\n".join(rows) + "\n")
    f.close()
    return Path(f.name)


class PickUnitsTest(unittest.TestCase):
    def test_selection_follows_order_and_target(self):
        path = write_tsv(["U2\t2\t3000\ta\tdoc", "U1\t1\t2500\tb\tdoc", "U3\t3\t4000\tc\tdoc"])
        chosen, total = pick_units.pick(pick_units.load(path), 5000)
        self.assertEqual([c["id"] for c in chosen], ["U1", "U2"])
        self.assertEqual(total, 5500)

    def test_short_backlog_is_below_eighty_percent(self):
        path = write_tsv(["U1\t1\t1000\ta\tdoc"])
        chosen, total = pick_units.pick(pick_units.load(path), 5000)
        self.assertLess(total, 5000 * 0.8)

    def test_wrong_column_count_is_rejected(self):
        path = write_tsv(["U1\t1\t1000\tonly-three"])
        with self.assertRaises(SystemExit):
            pick_units.load(path)


if __name__ == "__main__":
    unittest.main()
