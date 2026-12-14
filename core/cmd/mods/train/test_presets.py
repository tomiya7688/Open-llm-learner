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

    # {"責務":{"test_size_presets_exist":"大きさのプリセット size-small と size-large がある（U342）"}}
    def test_size_presets_exist(self):
        ids = [p["id"] for p in presets.PRESETS]
        self.assertIn("size-small", ids)
        self.assertIn("size-large", ids)

    # {"責務":{"test_every_settings_key_is_a_trainer_default":"全プリセットの設定キーが trainer.DEFAULTS にある（U342）"}}
    def test_every_settings_key_is_a_trainer_default(self):
        for p in presets.PRESETS:
            with self.subTest(preset=p["id"]):
                unknown = set(p["settings"]) - set(trainer.DEFAULTS)
                self.assertEqual(unknown, set())

    # {"責務":{"test_size_large_has_more_parameters_than_size_small":"size-large の既存の make_model で数えたパラメータ数が size-small より多い（U342）"},
    #  "処理":["両方の recipe を作って trainer.settings で検査する","trainer.make_model で作り、パラメータ数を数える"]}
    # {"責務":{"test_design_example_presets_exist":"設計書の Preset 例（Local Code Edit・Game Help・Local Coding LLM）の三つがあり、学習の検査を通る"}}
    def test_design_example_presets_exist(self):
        ids = {p["id"] for p in presets.PRESETS}
        for want in ("code-edit", "game-help", "coding-lora"):
            self.assertIn(want, ids)
        for want in ("code-edit", "game-help", "coding-lora"):
            res = presets.preset_apply({"preset": want})
            cfg = trainer.settings({"recipe": res["recipe"]})  # 不正な鍵や範囲外なら例外になる
            self.assertEqual(cfg["recipe_id"], f"{want}+rule-standard")

    # {"責務":{"test_coding_lora_keeps_lora_rank":"coding-lora は LoRA の階数を正の値で持つ（土台の学習で 0 に上書きされるのは lora-base と別の経路）"}}
    def test_coding_lora_keeps_lora_rank(self):
        settings = next(p["settings"] for p in presets.PRESETS if p["id"] == "coding-lora")
        self.assertGreater(settings["lora_rank"], 0)
        self.assertEqual(settings["lora_target"], "all")

    def test_size_large_has_more_parameters_than_size_small(self):
        def count(preset_id):
            res = presets.preset_apply({"preset": preset_id})
            cfg = trainer.settings({"recipe": res["recipe"]})
            model = trainer.make_model(cfg)
            return sum(p.numel() for p in model.parameters())

        self.assertGreater(count("size-large"), count("size-small"))

    # {"責務":{"test_seq2seq_presets_exist_with_required_fields":"翻訳・校正・補足説明の三件（U652）がある。id・purpose・settings を持ち、設定が seq2seq の範囲（d_model・n_head・n_layer）と trainer の名前に合う"},
    #  "処理":["三件の id の存在を確かめる","必須の項目と、設定の値の範囲と倍数の関係を確かめる"]}
    def test_seq2seq_presets_exist_with_required_fields(self):
        by_id = {p["id"]: p for p in presets.PRESETS}
        for name in ("translate", "proofread", "annotate"):
            with self.subTest(preset=name):
                self.assertIn(name, by_id)
                p = by_id[name]
                self.assertTrue(p["id"])
                self.assertTrue(p["purpose"])
                s = p["settings"]
                self.assertEqual(set(s) - set(trainer.DEFAULTS), set())
                # seq2seq の範囲: d_model は 8〜256、n_head は 1〜8、n_layer は 1〜4、n_head で割り切れる
                self.assertTrue(8 <= s["d_model"] <= 256)
                self.assertTrue(1 <= s["n_head"] <= 8)
                self.assertTrue(1 <= s["n_layer"] <= 4)
                self.assertEqual(s["d_model"] % s["n_head"], 0)
                self.assertNotIn("max_len", s)

    # {"責務":{"test_size_medium_combines_with_every_rule":"size-medium が全ての学習規則と組み合わせて検査を通り、パラメータ数が small と large の間になる（U534）"},
    #  "処理":["全規則で preset_apply と trainer.settings を通す","make_model でパラメータ数を数えて大小を比べる"]}
    def test_size_medium_combines_with_every_rule(self):
        for r in presets.RULES:
            with self.subTest(rule=r["id"]):
                res = presets.preset_apply({"preset": "size-medium", "rule": r["id"]})
                cfg = trainer.settings({"recipe": res["recipe"]})
                self.assertEqual(cfg["recipe_id"], f'size-medium+{r["id"]}')
                self.assertEqual(cfg["d_model"], 256)

        def count(preset_id):
            cfg = trainer.settings({"recipe": presets.preset_apply({"preset": preset_id})["recipe"]})
            return sum(p.numel() for p in trainer.make_model(cfg).parameters())

        self.assertLess(count("size-small"), count("size-medium"))
        self.assertLess(count("size-medium"), count("size-large"))


    # 用途の三段（試す・標準・慎重）。翻訳・校正・補足は既存の名前が標準、検索・判断は -standard が標準（U714）
    FAMILIES = {
        "translate": ("translate-fast", "translate", "translate-careful"),
        "proofread": ("proofread-fast", "proofread", "proofread-careful"),
        "annotate": ("annotate-fast", "annotate", "annotate-careful"),
        "search": ("search-fast", "search-standard", "search-careful"),
        "judgment": ("judgment-fast", "judgment-standard", "judgment-careful"),
    }

    # {"責務":{"test_ids_are_unique_and_required_fields_present":"名前が重複せず、全プリセットに id・purpose・settings がある（U714）"}}
    def test_ids_are_unique_and_required_fields_present(self):
        ids = [p["id"] for p in presets.PRESETS]
        self.assertEqual(len(ids), len(set(ids)))
        for p in presets.PRESETS:
            with self.subTest(preset=p["id"]):
                self.assertTrue(p["id"] and p["purpose"] and p["settings"])
                self.assertEqual(set(p), {"id", "purpose", "settings"})

    # {"責務":{"test_each_purpose_has_at_least_three_presets":"翻訳・校正・補足・検索・判断が各 3 件以上あり、各件数の下限を割らない（U714）"}}
    def test_each_purpose_has_at_least_three_presets(self):
        ids = {p["id"] for p in presets.PRESETS}
        for purpose, members in self.FAMILIES.items():
            with self.subTest(purpose=purpose):
                self.assertGreaterEqual(len(members), 3)
                self.assertTrue(set(members) <= ids)

    # {"責務":{"test_families_are_consistent_with_rules":"各用途で steps が 試す < 標準 < 慎重 の順になり、規則（quick・standard・careful）の順と同じ向きに並ぶ。seq2seq 系は seq2seq の範囲に収まる（U714）"}}
    def test_families_are_consistent_with_rules(self):
        by_id = {p["id"]: p["settings"] for p in presets.PRESETS}
        rules = {r["id"]: r["settings"] for r in presets.RULES}
        self.assertLess(rules["rule-quick"]["steps"], rules["rule-standard"]["steps"])
        self.assertLess(rules["rule-standard"]["steps"], rules["rule-careful"]["steps"])
        self.assertGreater(rules["rule-quick"]["lr"], rules["rule-standard"]["lr"])
        self.assertGreater(rules["rule-standard"]["lr"], rules["rule-careful"]["lr"])
        for purpose, (fast, std, careful) in self.FAMILIES.items():
            with self.subTest(purpose=purpose):
                self.assertLess(by_id[fast]["steps"], by_id[std]["steps"])
                self.assertLess(by_id[std]["steps"], by_id[careful]["steps"])
                self.assertLessEqual(by_id[fast]["d_model"], by_id[std]["d_model"])
                self.assertLessEqual(by_id[std]["d_model"], by_id[careful]["d_model"])
                if purpose in ("translate", "proofread", "annotate"):
                    for name in (fast, std, careful):
                        s = by_id[name]
                        self.assertTrue(8 <= s["d_model"] <= 256 and 1 <= s["n_layer"] <= 4 and 1 <= s["n_head"] <= 8)
                        self.assertEqual(s["d_model"] % s["n_head"], 0)
                        self.assertNotIn("max_len", s)

    # {"責務":{"test_new_presets_apply_with_every_rule":"追加した全プリセットが全規則と組み合わせて trainer の検査を通る（U714）"}}
    def test_new_presets_apply_with_every_rule(self):
        for members in self.FAMILIES.values():
            for name in members:
                for r in presets.RULES:
                    with self.subTest(preset=name, rule=r["id"]):
                        res = presets.preset_apply({"preset": name, "rule": r["id"]})
                        trainer.settings({"recipe": res["recipe"]})

    # {"責務":{"test_rules_carry_a_description":"preset_list の各規則に空でない description があり、既存の鍵（id・purpose・settings）は変わらない（U1405）"},
    #  "処理":["各規則の description が空でない文字列か確かめる","id・purpose・settings の鍵が残っていることを確かめる"]}
    def test_rules_carry_a_description(self):
        for r in presets.preset_list()["rules"]:
            with self.subTest(rule=r["id"]):
                self.assertIsInstance(r["description"], str)
                self.assertTrue(r["description"])
                self.assertTrue({"id", "purpose", "settings"} <= set(r))

    # {"責務":{"test_unknown_rule_name_gives_empty_description":"learn_rule_text に無い規則は description が空の文字列になる（U1405）"},
    #  "処理":["RULES に一時的に知らない名前の規則を足し、preset_list の description を確かめる","元の RULES に戻す"]}
    def test_unknown_rule_name_gives_empty_description(self):
        original = presets.RULES
        presets.RULES = original + ({"id": "rule-unknown", "purpose": "試験用", "settings": {"method": "adamw"}},)
        try:
            by_id = {r["id"]: r for r in presets.preset_list()["rules"]}
        finally:
            presets.RULES = original
        self.assertEqual(by_id["rule-unknown"]["description"], "")
        self.assertTrue(by_id["rule-standard"]["description"])

    # {"責務":{"test_speech_presets_have_system_and_pass_the_check":"やさしい日本語・丁寧語の二つ（U2002）があり、指示文（SYSTEM_TEXTS）を持ち、学習の検査を通る"},
    #  "処理":["二つの id の存在と指示文の文字列を確かめる","preset_apply と trainer.settings を通す"]}
    def test_speech_presets_have_system_and_pass_the_check(self):
        by_id = {p["id"]: p for p in presets.PRESETS}
        for name in ("easy-japanese", "polite-japanese"):
            with self.subTest(preset=name):
                self.assertIn(name, by_id)
                self.assertTrue(by_id[name]["purpose"])
                self.assertIsInstance(presets.SYSTEM_TEXTS[name], str)
                self.assertTrue(presets.SYSTEM_TEXTS[name].strip())
                self.assertEqual(set(by_id[name]["settings"]) - set(trainer.DEFAULTS), set())
                res = presets.preset_apply({"preset": name})
                cfg = trainer.settings({"recipe": res["recipe"]})  # 不正なら例外になる
                self.assertEqual(cfg["recipe_id"], f"{name}+rule-standard")

    # {"責務":{"test_system_texts_belong_to_presets":"指示文の表のキーは全て実在するプリセットの id で、他のプリセットは指示文を持たない（U2002）"}}
    def test_system_texts_belong_to_presets(self):
        ids = {p["id"] for p in presets.PRESETS}
        self.assertEqual(set(presets.SYSTEM_TEXTS) - ids, set())
        self.assertEqual(set(presets.SYSTEM_TEXTS), {"easy-japanese", "polite-japanese"})


if __name__ == "__main__":
    unittest.main()
