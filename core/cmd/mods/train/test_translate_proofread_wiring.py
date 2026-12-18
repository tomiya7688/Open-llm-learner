# 翻訳・校正のプリセットを選んで学習の設定に入ることの試験（W7）。
# {"責務":{"module":"翻訳（translate）と校正（proofread）のプリセットが、学習画面の一覧（preset_list）に出て、選ぶと学習の recipe の設定に入ることを確かめる"},
#  "処理":["preset_list の一覧に二つの id があり、画面が受ける構造（transformer・lstm）であることを確かめる","preset_apply で recipe に用途の設定が入り、利用者の上書きが優先されることを確かめる","seq2seq の preset の既定の差し替えが同じ設定を使うことを確かめる"]}
import unittest

import presets
import seq2seq

# 学習画面（app.js の SUPPORTED_ARCH）が受ける構造
SCREEN_ARCHES = ("transformer", "lstm")


class TranslateProofreadWiringTest(unittest.TestCase):
    # {"責務":{"test_translate_and_proofread_are_listed_for_screen":"翻訳と校正の二つが preset_list の一覧にあり、学習画面が受ける構造である"}}
    def test_translate_and_proofread_are_listed_for_screen(self):
        listed = {p["id"]: p for p in presets.preset_list()["presets"]}
        for name in ("translate", "proofread"):
            with self.subTest(preset=name):
                self.assertIn(name, listed)
                self.assertIn(listed[name]["settings"]["arch"], SCREEN_ARCHES)
                self.assertTrue(listed[name]["purpose"])

    # {"責務":{"test_selected_preset_enters_recipe_settings":"翻訳と校正を選ぶと、用途の設定が recipe に入り、利用者の上書きが優先される"}}
    def test_selected_preset_enters_recipe_settings(self):
        for name in ("translate", "proofread"):
            with self.subTest(preset=name):
                expected = next(p["settings"] for p in presets.PRESETS if p["id"] == name)
                res = presets.preset_apply({"preset": name})
                settings = res["recipe"]["settings"]
                self.assertTrue(res["recipe"]["id"].startswith(name + "+"))
                # 用途の設定（d_model など）が入っている
                for key, value in expected.items():
                    if key not in presets.RULES[1]["settings"]:
                        self.assertEqual(settings[key], value)
                # 利用者の上書きは用途の設定より優先される
                over = presets.preset_apply({"preset": name, "overrides": {"d_model": 64}})
                self.assertEqual(over["recipe"]["settings"]["d_model"], 64)

    # {"責務":{"test_seq2seq_uses_selected_preset_defaults":"seq2seq が翻訳と校正の preset の既定（d_model・n_layer など）を使い、未知の名前は拒否する"}}
    def test_seq2seq_uses_selected_preset_defaults(self):
        defaults, ignored = seq2seq._preset_defaults("translate")
        self.assertEqual(defaults["d_model"], 128)
        self.assertEqual(defaults["n_layer"], 2)
        self.assertIsInstance(ignored, list)
        defaults2, _ = seq2seq._preset_defaults("proofread")
        self.assertEqual(defaults2["d_model"], 96)
        with self.assertRaises(ValueError):
            seq2seq._preset_defaults("no-such-preset")


if __name__ == "__main__":
    unittest.main()
