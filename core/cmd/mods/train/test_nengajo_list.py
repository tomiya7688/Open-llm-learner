"""nengajo_list の試験（U4204）。"""

import unittest

from nengajo_list import nengajo_list


class NengajoListTest(unittest.TestCase):
    # 試験: 喪中の人を除き、宛名の順に並べる
    def test_喪中の人を除き宛名の順に並べる(self):
        people = [
            {"name": "佐藤", "mourning": False},
            {"name": "田中", "mourning": True},
            {"name": "鈴木", "mourning": False},
        ]
        result = nengajo_list(people, "年賀")
        self.assertEqual(result, ["佐藤", "鈴木"])

    # 試験: 対応していない季節は ValueError
    def test_対応していない季節はValueError(self):
        with self.assertRaises(ValueError):
            nengajo_list([], "夏")

    # 試験: 名前が空、または喪中の印が真偽値でなければ ValueError
    def test_名簿の行が不正ならValueError(self):
        with self.assertRaises(ValueError):
            nengajo_list([{"name": " ", "mourning": False}], "年賀")
        with self.assertRaises(ValueError):
            nengajo_list([{"name": "佐藤", "mourning": "no"}], "年賀")
        with self.assertRaises(ValueError):
            nengajo_list([{"name": "佐藤"}], "年賀")


if __name__ == "__main__":
    unittest.main()
