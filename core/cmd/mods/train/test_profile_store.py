# 設定の保存・読込の試験（U1203・O4）。一時フォルダだけを使う。
# {"責務":{"test_profile_store":"profile_store の保存・読込・token を含む鍵の拒否・未知の鍵の拒否を確かめる"},
#  "処理":["保存して読み戻すと同じ内容になる","token を含む鍵（HF_TOKEN・token・ネストの鍵）は保存も読込も拒否する","未知の鍵は保存も読込も拒否する","成果物フォルダが無い・外を指す時は拒否する"],
#  "引数":{},"戻り値":"なし","副作用":"一時フォルダを使う"}
import json
import os
import tempfile
import unittest

import learn_files
import profile_store


# {"責務":{"ProfileStoreTest":"profile_store の単体試験"},"引数":{},"戻り値":{},"副作用":{}}
class ProfileStoreTest(unittest.TestCase):
    # {"責務":{"setUp":"成果物フォルダを一つ作る"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.join(self.tmp.name, "models")
        os.makedirs(os.path.join(self.root, "a-model"))
        self.folder = os.path.join(self.root, "a-model")
        self.profile = {"threads": 4, "ram_limit_mb": 2048, "time_window": {"start": "22:00", "end": "07:00"}, "goal": "review"}

    # {"責務":{"test_save_then_load_round_trips":"保存した設定を読み戻すと同じ内容になり、profile.json だけができる"},"引数":{},"戻り値":"なし"}
    def test_save_then_load_round_trips(self):
        r = profile_store.save_profile({"root": self.root, "name": "a-model", "profile": self.profile})
        self.assertEqual(r["keys"], sorted(self.profile))
        loaded = profile_store.load_profile({"root": self.root, "name": "a-model"})
        self.assertEqual(loaded["profile"], self.profile)
        self.assertTrue(os.path.isfile(os.path.join(self.folder, "profile.json")))

    # {"責務":{"test_token_keys_are_refused_on_save_and_load":"token を含む鍵は保存せず、profile.json にあっても読込で拒否する"},"引数":{},"戻り値":"なし"}
    def test_token_keys_are_refused_on_save_and_load(self):
        for bad in ({"HF_TOKEN": "x"}, {"token": "x"}, {"hf_token": "x"}, {"time_window": {"api_token": "x"}}):
            profile = dict(self.profile)
            profile.update(bad)
            with self.assertRaises(learn_files.LearnFilesError):
                profile_store.save_profile({"root": self.root, "name": "a-model", "profile": profile})
        self.assertFalse(os.path.exists(os.path.join(self.folder, "profile.json")))
        with open(os.path.join(self.folder, "profile.json"), "w", encoding="utf-8") as f:
            json.dump({"threads": 1, "HF_TOKEN": "secret"}, f)
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_store.load_profile({"root": self.root, "name": "a-model"})

    # {"責務":{"test_unknown_keys_are_refused":"許されていない鍵は保存も読込も拒否する"},"引数":{},"戻り値":"なし"}
    def test_unknown_keys_are_refused(self):
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_store.save_profile({"root": self.root, "name": "a-model", "profile": {"unknown_key": 1}})
        with open(os.path.join(self.folder, "profile.json"), "w", encoding="utf-8") as f:
            json.dump({"mystery": True}, f)
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_store.load_profile({"root": self.root, "name": "a-model"})

    # {"責務":{"test_rejects_bad_input_and_missing_files":"辞書でない設定・無い profile.json・外を指す名前は拒否する"},"引数":{},"戻り値":"なし"}
    def test_rejects_bad_input_and_missing_files(self):
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_store.save_profile({"root": self.root, "name": "a-model", "profile": ["x"]})
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_store.load_profile({"root": self.root, "name": "a-model"})
        for name in ("../x", "/etc", "missing"):
            with self.assertRaises(learn_files.LearnFilesError):
                profile_store.save_profile({"root": self.root, "name": name, "profile": self.profile})


if __name__ == "__main__":
    unittest.main()
