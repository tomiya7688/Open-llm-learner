# 学習しない Recipe（rule_build・rule_run）の試験。種類ごとの作成と照合・整形、入力の誤りの拒否を確かめる。
# {"責務":{"module":"keyword・regex・template の作成と実行、成果物の形式、入力の誤りを確かめる"},
#  "処理":["各種類を作って実行する","不正な入力を拒否するか確かめる"],
#  "補足":"学習の手順が無いことは、成果物が params だけを持つことで確かめる。"}
import json
import os
import tempfile
import unittest

import rule_recipe


class RuleRecipeTest(unittest.TestCase):
    def _build(self, kind, params):
        d = tempfile.mkdtemp()
        rule_recipe.rule_build({"kind": kind, "params": params, "out_dir": d})
        return d

    def test_keyword_needs_every_term(self):
        d = self._build("keyword", {"terms": ["猫", "犬"]})
        self.assertTrue(rule_recipe.rule_run({"model_dir": d, "input": "猫と犬"})["matched"])
        res = rule_recipe.rule_run({"model_dir": d, "input": "猫だけ"})
        self.assertFalse(res["matched"])
        self.assertEqual(res["found"], ["猫"])

    def test_regex_returns_matches(self):
        d = self._build("regex", {"pattern": r"\d+"})
        res = rule_recipe.rule_run({"model_dir": d, "input": "a1 b22 c"})
        self.assertTrue(res["matched"])
        self.assertEqual(res["matches"], ["1", "22"])
        self.assertFalse(rule_recipe.rule_run({"model_dir": d, "input": "なし"})["matched"])

    def test_template_fills_fields(self):
        d = self._build("template", {"template": "{name}さん、{n}件です"})
        res = rule_recipe.rule_run({"model_dir": d, "values": {"name": "山田", "n": "3"}})
        self.assertEqual(res["text"], "山田さん、3件です")

    def test_template_missing_value_is_refused(self):
        d = self._build("template", {"template": "{name}"})
        with self.assertRaises(ValueError):
            rule_recipe.rule_run({"model_dir": d, "values": {}})

    def test_artifact_has_no_training_data(self):
        d = self._build("keyword", {"terms": ["a"]})
        with open(os.path.join(d, "rule.json"), encoding="utf-8") as f:
            doc = json.load(f)
        self.assertEqual(set(doc), {"format", "version", "kind", "params"})
        self.assertEqual(doc["format"], rule_recipe.FORMAT)

    def test_bad_inputs_are_refused(self):
        d = tempfile.mkdtemp()
        bad = [
            {"kind": "xx", "params": {}, "out_dir": d},
            {"kind": "keyword", "params": {"terms": []}, "out_dir": d},
            {"kind": "keyword", "params": {"terms": [""]}, "out_dir": d},
            {"kind": "regex", "params": {"pattern": "("}, "out_dir": d},
            {"kind": "regex", "params": {"pattern": "x" * 201}, "out_dir": d},
            {"kind": "template", "params": {"template": ""}, "out_dir": d},
            {"kind": "keyword", "params": {"terms": ["a"]}, "out_dir": ""},
        ]
        for req in bad:
            with self.subTest(req=req), self.assertRaises(ValueError):
                rule_recipe.rule_build(req)

    def test_run_refuses_long_or_wrong_input(self):
        d = self._build("regex", {"pattern": "a"})
        with self.assertRaises(ValueError):
            rule_recipe.rule_run({"model_dir": d, "input": "a" * 5000})
        with self.assertRaises(ValueError):
            rule_recipe.rule_run({"model_dir": d, "input": 3})

    def test_missing_artifact_is_refused(self):
        with self.assertRaises(ValueError):
            rule_recipe.rule_run({"model_dir": tempfile.mkdtemp(), "input": "a"})


if __name__ == "__main__":
    unittest.main()
