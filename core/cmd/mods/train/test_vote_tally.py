#!/usr/bin/env python3
# 得票数の集計の試験（U4407）。得票の数え方、空欄と名簿にない名前の扱い、不正な入力の ValueError を確かめる。
# {"責務":{"VoteTallyTest":"tally_votes の振る舞いを確かめる"},
#  "処理":["得票数と無効票の数え方を確かめる","得票の多い順と同数の時の名簿の順を確かめる","不正な入力で ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vote_tally  # noqa: E402


class VoteTallyTest(unittest.TestCase):
    # {"責務":{"VoteTallyTest":"得票数の集計を試験する"},"処理":["数え方・並び・不正入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_空欄と候補にない名前は無効票として数える(self):
        # {"責務":{"test_空欄と候補にない名前は無効票として数える":"空欄・空白・名簿にない名前が無効票になることを確かめる"},"処理":["空欄・空白・名簿外の名前を含む投票を入れる","山田 2、佐藤 1、無効 3 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        ballots = ["山田", "", "佐藤", "鈴木", "  ", "山田"]
        result = vote_tally.tally_votes(ballots, ["山田", "佐藤"])
        self.assertEqual(result["votes"], [
            {"candidate": "山田", "count": 2},
            {"candidate": "佐藤", "count": 1},
        ])
        self.assertEqual(result["invalid"], 3)

    def test_得票が0の候補も含め得票の多い順に並べる(self):
        # {"責務":{"test_得票が0の候補も含め得票の多い順に並べる":"得票 0 の候補を含め、多い順かつ同数は名簿の順になることを確かめる"},"処理":["同数の候補を含む投票を入れる","名簿の順が保たれることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        result = vote_tally.tally_votes(["丙", "乙", "丙"], ["甲", "乙", "丙"])
        self.assertEqual(result["votes"], [
            {"candidate": "丙", "count": 2},
            {"candidate": "乙", "count": 1},
            {"candidate": "甲", "count": 0},
        ])
        self.assertEqual(result["invalid"], 0)

    def test_不正な入力はValueErrorにする(self):
        # {"責務":{"test_不正な入力はValueErrorにする":"名簿・投票用紙の不正を拒否することを確かめる"},"処理":["名簿の空・重複を拒否する","投票用紙が文字列でない場合を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            vote_tally.tally_votes(["甲"], ["甲", "甲"])
        with self.assertRaises(ValueError):
            vote_tally.tally_votes(["甲"], ["甲", ""])
        with self.assertRaises(ValueError):
            vote_tally.tally_votes(["甲", None], ["甲"])
        with self.assertRaises(ValueError):
            vote_tally.tally_votes("甲", ["甲"])


if __name__ == "__main__":
    unittest.main()
