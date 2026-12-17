"""neo_port_check の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_port_check import check_port


class TestCheckPort(unittest.TestCase):
    # 正常系: 1024 以上の有効なポートは ok で問題が無いこと
    def test_valid_unprivileged_port(self):
        self.assertEqual(check_port(8080), {"ok": True, "problems": []})

    # 正常系: 1〜1023 は ok のまま予約ポートの警告が入ること
    def test_well_known_port_warns(self):
        result = check_port(80)
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 拒否系: 範囲外（0 と 65536）は ok が False
    def test_out_of_range_is_not_ok(self):
        self.assertFalse(check_port(0)["ok"])
        self.assertFalse(check_port(65536)["ok"])

    # 拒否系: bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_port(True)

    # 拒否系: 非 int は TypeError
    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_port("80")


if __name__ == "__main__":
    unittest.main()
