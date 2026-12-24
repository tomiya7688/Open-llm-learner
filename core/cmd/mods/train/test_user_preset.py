# 利用者の Preset の保存と読込（user_preset.py）の試験（N202）。名前の検査・往復・存在しない名前・パス操作の拒否を確かめる。一時ディレクトリだけを使い、通信はしない。
# {"責務":{"module":"保存と読込の往復、名前の許可・拒否（../x などを含む）、存在しない名前、不正な入力の拒否を確かめる"}}
import json
import os
import shutil
import tempfile
import unittest

from user_preset import load_preset, save_preset


class UserPresetTest(unittest.TestCase):
    # {"責務":{"setUp":"試験用の一時ディレクトリを作る"}}
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.store = os.path.join(self.tmp, "presets")

    # {"責務":{"tearDown":"試験用の一時ディレクトリを消す"}}
    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # {"責務":{"test_save_then_load_round_trip":"保存した設定を読み込むと同じ内容が得られる（日本語の値を含む）"}}
    def test_save_then_load_round_trip(self):
        cfg = {"layers": 4, "note": "やさしい日本語"}
        path = save_preset(self.store, "my-preset_1", cfg)
        self.assertTrue(os.path.isfile(path))
        self.assertEqual(load_preset(self.store, "my-preset_1"), cfg)

    # {"責務":{"test_saved_file_is_json_under_store_dir":"保存先は store_dir 直下の <name>.json で、中身は JSON として読める"}}
    def test_saved_file_is_json_under_store_dir(self):
        path = save_preset(self.store, "abc", {"k": 1})
        self.assertEqual(os.path.dirname(path), self.store)
        with open(path, encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"k": 1})

    # {"責務":{"test_traversal_names_are_rejected":"../x や区切りを含む名前は ValueError になり、ファイルは作られない"}}
    def test_traversal_names_are_rejected(self):
        for bad in ["../x", "..", "a/b", "a\\b", "/abs", "x/../y"]:
            with self.subTest(name=bad):
                with self.assertRaises(ValueError):
                    save_preset(self.store, bad, {})
                with self.assertRaises(ValueError):
                    load_preset(self.store, bad)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "x.json")))

    # {"責務":{"test_name_length_and_charset_limits":"空・41 文字以上・記号や改行を含む名前は拒否し、40 文字は許可する"}}
    def test_name_length_and_charset_limits(self):
        for bad in ["", "a" * 41, "a.b", "a b", "a\n", "名前"]:
            with self.subTest(name=bad):
                with self.assertRaises(ValueError):
                    save_preset(self.store, bad, {})
        self.assertTrue(save_preset(self.store, "a" * 40, {}).endswith("a" * 40 + ".json"))

    # {"責務":{"test_load_missing_name_raises_file_not_found":"存在しない名前の読込は FileNotFoundError（日本語メッセージ）になる"}}
    def test_load_missing_name_raises_file_not_found(self):
        with self.assertRaises(FileNotFoundError) as cm:
            load_preset(self.store, "nothing")
        self.assertIn("見つかりません", str(cm.exception))

    # {"責務":{"test_save_overwrites_existing_preset":"同じ名前で保存すると内容が新しい設定に置き換わる"}}
    def test_save_overwrites_existing_preset(self):
        save_preset(self.store, "p", {"a": 1})
        save_preset(self.store, "p", {"b": 2})
        self.assertEqual(load_preset(self.store, "p"), {"b": 2})

    # {"責務":{"test_non_dict_config_is_rejected":"dict でない設定の保存は ValueError になる"}}
    def test_non_dict_config_is_rejected(self):
        with self.assertRaises(ValueError):
            save_preset(self.store, "p", ["not", "dict"])

    # {"責務":{"test_non_string_name_is_rejected":"文字列でない名前は ValueError になる"}}
    def test_non_string_name_is_rejected(self):
        with self.assertRaises(ValueError):
            save_preset(self.store, None, {})


if __name__ == "__main__":
    unittest.main()
