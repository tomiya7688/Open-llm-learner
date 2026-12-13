"""学習規則の説明文（learn_rule_text）の試験。"""

import unittest

from learn_rule_text import learn_rule_description
from presets import RULES


class LearnRuleTextTest(unittest.TestCase):
    """三つの規則の説明が一つずつあり、規則名の抜けや未知の名前を確かめる。"""

    # 試験の対象にする三つの規則名（試す・標準・慎重）
    RULE_IDS = ("rule-quick", "rule-standard", "rule-careful")

    def test_three_rules_each_have_one_nonempty_line(self):
        # 三つの規則それぞれに、空でない一行の説明がある
        for rule_id in self.RULE_IDS:
            with self.subTest(rule_id=rule_id):
                text = learn_rule_description(rule_id)
                self.assertIsInstance(text, str)
                self.assertTrue(text.strip())
                self.assertNotIn("\n", text)

    def test_three_rules_have_distinct_texts(self):
        # 三つの説明は互いに異なる（同じ文言の使い回しを防ぐ）
        texts = [learn_rule_description(r) for r in self.RULE_IDS]
        self.assertEqual(len(set(texts)), 3)

    def test_every_existing_rule_name_has_description(self):
        # presets.py の RULES にある規則名の全てに説明がある
        names = [r["id"] for r in RULES]
        self.assertTrue(names)
        for name in names:
            with self.subTest(rule_id=name):
                self.assertTrue(learn_rule_description(name).strip())

    def test_rule_names_match_presets(self):
        # 試験の規則名は、既存の規則名と一致する（新しい名前を作っていない）
        names = {r["id"] for r in RULES}
        for rule_id in self.RULE_IDS:
            self.assertIn(rule_id, names)

    def test_unknown_rule_name_raises_value_error(self):
        # 未知の規則名は ValueError になり、既定の説明を返さない
        for bad in ("rule-unknown", "", None):
            with self.subTest(rule_id=bad):
                with self.assertRaises(ValueError):
                    learn_rule_description(bad)


if __name__ == "__main__":
    unittest.main()
