#!/usr/bin/env python3
# 文書ルールの学習データの生成（U3903）の試験。prompt と completion の形・例文ごとの組・空の拒否を確かめる。
# {"責務":{"RuleDatasetTest":"ルールと例文の組の形と拒否の条件が守られることを確かめる"},
#  "処理":["既知のルールで prompt と completion を比べる","例文の数だけ組ができることを確かめる","例文なし・空の文字列の ValueError を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_dataset  # noqa: E402


class RuleDatasetTest(unittest.TestCase):
    # {"責務":{"RuleDatasetTest":"ルール文と例文の組の作り方と拒否の条件を確かめる"},
    #  "処理":["既知の例の prompt と completion を比べる","複数の例文で組の数を確かめる","不正な入力で ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_known_prompt_and_completion(self):
        # prompt はルール文と入力をつないだ文になり、completion は出力そのもの
        rules = [{"rule": "敬語を使う", "examples": [{"input": "行く", "output": "行かれます"}]}]
        self.assertEqual(
            rule_dataset.rule_pairs(rules),
            [{"prompt": "ルール: 敬語を使う\n入力: 行く", "completion": "行かれます"}],
        )

    def test_one_pair_per_example_in_order(self):
        # 例文ごとに一つの組ができ、ルールの順と例文の順を保つ
        rules = [
            {"rule": "A", "examples": [{"input": "1", "output": "x"}, {"input": "2", "output": "y"}]},
            {"rule": "B", "examples": [{"input": "3", "output": "z"}]},
        ]
        pairs = rule_dataset.rule_pairs(rules)
        self.assertEqual([p["completion"] for p in pairs], ["x", "y", "z"])
        self.assertEqual(pairs[2]["prompt"], "ルール: B\n入力: 3")

    def test_empty_rule_list_gives_empty_list(self):
        # ルールが空の列なら、組も空になる
        self.assertEqual(rule_dataset.rule_pairs([]), [])

    def test_rejects_rule_without_examples(self):
        # 例文がない、または空の列のルールは拒否する
        with self.assertRaises(ValueError):
            rule_dataset.rule_pairs([{"rule": "A", "examples": []}])
        with self.assertRaises(ValueError):
            rule_dataset.rule_pairs([{"rule": "A"}])

    def test_rejects_empty_strings(self):
        # ルール文・入力・出力のいずれかが空や空白だけなら拒否する
        with self.assertRaises(ValueError):
            rule_dataset.rule_pairs([{"rule": "", "examples": [{"input": "a", "output": "b"}]}])
        with self.assertRaises(ValueError):
            rule_dataset.rule_pairs([{"rule": "A", "examples": [{"input": " ", "output": "b"}]}])
        with self.assertRaises(ValueError):
            rule_dataset.rule_pairs([{"rule": "A", "examples": [{"input": "a", "output": ""}]}])

    def test_rejects_non_list(self):
        # rules が list でなければ拒否する
        with self.assertRaises(ValueError):
            rule_dataset.rule_pairs({"rule": "A", "examples": []})


if __name__ == "__main__":
    unittest.main()
