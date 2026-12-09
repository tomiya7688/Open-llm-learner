# 用途プリセットと学習規則（presets.py）の試験（U206・U207）。全てのプリセットと規則が学習の検査を通ること、誤りが拒否されることを確かめる。
# {"責務":{"module":"全組の検査通過、組み合わせの recipe 形式、未知の名前・範囲外の値・未知のキーの拒否"}}
import unittest

import presets
import trainer


class PresetsTest(unittest.TestCase):
    # {"責務":{"test_every_preset_and_rule_passes_the_trainer_check":"各プリセット × 各規則が trainer.settings を通る（U206・U207）"}}
    def test_every_preset_and_rule_passes_the_trainer_check(self):
        for p in presets.PRESETS:
            for r in presets.RULES:
                with self.subTest(preset=p["id"], rule=r["id"]):
                    res = presets.preset_apply({"preset": p["id"], "rule": r["id"]})
                    cfg = trainer.settings({"recipe": res["recipe"]})
                    self.assertEqual(cfg["recipe_id"], f'{p["id"]}+{r["id"]}')
                    self.assertEqual(cfg["arch"], p["settings"]["arch"])
                    self.assertEqual(cfg["method"], r["settings"]["method"])

    # {"責務":{"test_default_rule_is_standard":"規則を省くと rule-standard が使われる"}}
    def test_default_rule_is_standard(self):
        res = presets.preset_apply({"preset": "chat-tiny"})
        self.assertTrue(res["recipe"]["id"].endswith("+rule-standard"))

    # {"責務":{"test_overrides_win_over_preset_and_rule":"利用者の値が、プリセットと規則より優先される"}}
    def test_overrides_win_over_preset_and_rule(self):
        res = presets.preset_apply({"preset": "chat-tiny", "rule": "rule-standard", "overrides": {"steps": 7}})
        self.assertEqual(res["recipe"]["settings"]["steps"], 7)

    # {"責務":{"test_unknown_names_and_keys_are_refused":"未知のプリセット・規則・キーと、範囲外の値は拒否される"}}
    def test_unknown_names_and_keys_are_refused(self):
        with self.assertRaises(trainer.InputError):
            presets.preset_apply({"preset": "nope"})
        with self.assertRaises(trainer.InputError):
            presets.preset_apply({"preset": "chat-tiny", "rule": "nope"})
        with self.assertRaises(trainer.InputError):
            presets.preset_apply({"preset": "chat-tiny", "overrides": {"no_such_key": 1}})
        with self.assertRaises(trainer.InputError):
            presets.preset_apply({"preset": "chat-tiny", "overrides": {"lr": 5.0}})

    # {"責務":{"test_list_has_every_entry":"一覧に全てのプリセットと規則がある"}}
    def test_list_has_every_entry(self):
        res = presets.preset_list()
        self.assertEqual(len(res["presets"]), len(presets.PRESETS))
        self.assertEqual(len(res["rules"]), len(presets.RULES))


if __name__ == "__main__":
    unittest.main()
