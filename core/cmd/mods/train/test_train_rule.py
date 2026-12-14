# 学習規則（rule）を学習の入口で読む経路の試験（U1411）。学習は走らせず、設定の検査（trainer.settings）と要求の形で確かめる。
# {"責務":{"module":"rule 無しの従来の既定、rule の既定の効き、明示の値の優先、未知の rule の拒否、recipe 優先の経路を確かめる"}}
import unittest
from unittest import mock

import presets
import trainer


class TrainRuleTest(unittest.TestCase):
    # {"責務":{"test_without_rule_defaults_are_unchanged":"rule が無い時は従来どおり、規則の鍵が既定のまま（recipe_id は None）"}}
    def test_without_rule_defaults_are_unchanged(self):
        req = {"steps": 7}
        self.assertIs(trainer.apply_rule(req), req)
        cfg = trainer.settings(req)
        self.assertIsNone(cfg["recipe_id"])
        self.assertEqual(cfg["steps"], 7)
        self.assertEqual(cfg["lr"], trainer.DEFAULTS["lr"])
        self.assertEqual(cfg["method"], trainer.DEFAULTS["method"])

    # {"責務":{"test_rule_quick_settings_take_effect":"rule-quick を指定すると、規則の settings が既定として効く（recipe の id は rule: 付き）"}}
    def test_rule_quick_settings_take_effect(self):
        rule = {r["id"]: r for r in presets.RULES}["rule-quick"]
        cfg = trainer.settings(trainer.apply_rule({"rule": "rule-quick"}))
        self.assertEqual(cfg["recipe_id"], "rule:rule-quick")
        self.assertEqual(cfg["steps"], rule["settings"]["steps"])
        self.assertEqual(cfg["lr"], rule["settings"]["lr"])
        self.assertEqual(cfg["batch_size"], rule["settings"]["batch_size"])
        self.assertEqual(cfg["method"], rule["settings"]["method"])

    # {"責務":{"test_explicit_values_win_over_rule":"req に明示した値（steps・lr）が規則の値より優先される。規則の他の鍵は残る"}}
    def test_explicit_values_win_over_rule(self):
        cfg = trainer.settings(trainer.apply_rule({"rule": "rule-quick", "steps": 7, "lr": 1e-4}))
        self.assertEqual(cfg["steps"], 7)
        self.assertEqual(cfg["lr"], 1e-4)
        self.assertEqual(cfg["batch_size"], 16)  # rule-quick の batch_size（明示していない鍵）

    # {"責務":{"test_other_keys_are_not_changed":"apply_rule は rule と recipe 以外の鍵（out_dir など）を変えない"}}
    def test_other_keys_are_not_changed(self):
        req = {"rule": "rule-standard", "out_dir": "/tmp/x", "seed": 3}
        out = trainer.apply_rule(req)
        self.assertEqual(out["out_dir"], "/tmp/x")
        self.assertEqual(out["seed"], 3)
        self.assertEqual(out["rule"], "rule-standard")
        self.assertEqual(out["recipe"]["id"], "rule:rule-standard")

    # {"責務":{"test_unknown_rule_is_refused":"未知の rule と文字列でない rule は InputError になる"}}
    def test_unknown_rule_is_refused(self):
        with self.assertRaises(trainer.InputError):
            trainer.apply_rule({"rule": "no-such-rule"})
        with self.assertRaises(trainer.InputError):
            trainer.apply_rule({"rule": 3})
        with self.assertRaises(trainer.InputError):
            trainer.train({"rule": "no-such-rule"})  # 学習は始まらず、入力の誤りとして返る

    # {"責務":{"test_recipe_wins_over_rule":"recipe と rule が両方ある時は recipe が使われ、rule は無視される"}}
    def test_recipe_wins_over_rule(self):
        recipe = {"id": "custom", "settings": {"steps": 9}}
        req = {"recipe": recipe, "rule": "rule-careful"}
        self.assertIs(trainer.apply_rule(req), req)
        cfg = trainer.settings(trainer.apply_rule(req))
        self.assertEqual(cfg["recipe_id"], "custom")
        self.assertEqual(cfg["steps"], 9)
        self.assertEqual(cfg["lr"], trainer.DEFAULTS["lr"])  # rule-careful の lr は使われない

    # {"責務":{"test_train_entry_passes_rule_recipe_to_body":"train の入口で rule が recipe になり、本体（_train_body）へ渡る（学習は走らせない）"}}
    def test_train_entry_passes_rule_recipe_to_body(self):
        with mock.patch.object(trainer, "_train_body", return_value={"stopped": True}) as body:
            trainer.train({"rule": "rule-quick", "out_dir": "/tmp/rule-test-unused"})
        sent = body.call_args[0][0]
        self.assertEqual(sent["recipe"]["id"], "rule:rule-quick")
        self.assertEqual(sent["recipe"]["settings"]["steps"], 200)


if __name__ == "__main__":
    unittest.main()
