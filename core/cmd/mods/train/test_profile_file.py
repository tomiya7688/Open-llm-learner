# 設定の単独ファイルへの書き出し・取り込み（U1407）の試験。一時フォルダだけを使い、書き出し・取り込み・秘密の拒否・上書きの拒否・不正な鍵の拒否を確かめる。
# {"責務":{"test_profile_file":"profile_file の書き出し・取り込み・token の拒否・上書きの拒否・未知の鍵の拒否を確かめる"},
#  "処理":["書き出して、取り込むと同じ内容になる","token を含む鍵は書き出しも取り込みも拒否する","既存の profile.json は書き出し・取り込みとも上書きしない","未知の鍵は取り込みで拒否し、何も作らない","LEARN_OPS と OPS に二つの op がある"],
#  "引数":{},"戻り値":"なし","副作用":"一時フォルダだけを使う"}
import json
import os
import tempfile
import unittest

import learn_files
import profile_file
import profile_store
import serve_main
import trainer


# {"責務":{"ProfileFileTest":"profile_file の単体試験"},"引数":{},"戻り値":{},"副作用":{}}
class ProfileFileTest(unittest.TestCase):
    # {"責務":{"setUp":"成果物フォルダと書き出し先フォルダを一つずつ作り、設定を一つ保存する"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.join(self.tmp.name, "models")
        os.makedirs(os.path.join(self.root, "a-model"))
        self.dest = os.path.join(self.tmp.name, "usb")
        os.makedirs(self.dest)
        self.profile = {"threads": 4, "ram_limit_mb": 2048, "time_window": {"start": "22:00", "end": "07:00"}, "goal": "review"}
        profile_store.save_profile({"root": self.root, "name": "a-model", "profile": self.profile})

    # {"責務":{"_write":"一時フォルダに JSON の設定ファイルを書く（取り込みの検査の試験用）"},"引数":{"name":"ファイル名","obj":"書く辞書"},"戻り値":{"path":"書いたパス"},"副作用":{"ファイル":"一時フォルダ"}}
    def _write(self, name, obj):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f)
        return path

    # {"責務":{"test_export_then_import_round_trips":"書き出した profile.json を別の成果物へ取り込むと同じ内容になる"},"引数":{},"戻り値":"なし"}
    def test_export_then_import_round_trips(self):
        out = profile_file.export_profile({"root": self.root, "name": "a-model", "dest": self.dest})
        self.assertEqual(out["keys"], sorted(self.profile))
        self.assertEqual(out["file"], os.path.join(os.path.realpath(self.dest), "profile.json"))
        with open(out["file"], encoding="utf-8") as f:
            self.assertEqual(json.load(f), self.profile)
        os.makedirs(os.path.join(self.root, "b-model"))
        res = profile_file.import_profile({"root": self.root, "name": "b-model", "source": out["file"]})
        self.assertEqual(res["keys"], sorted(self.profile))
        loaded = profile_store.load_profile({"root": self.root, "name": "b-model"})
        self.assertEqual(loaded["profile"], self.profile)

    # {"責務":{"test_secret_keys_are_refused_on_export_and_import":"token を含む鍵は書き出しも取り込みも拒否し、ファイルを作らない"},"引数":{},"戻り値":"なし"}
    def test_secret_keys_are_refused_on_export_and_import(self):
        bad = dict(self.profile, HF_TOKEN="x")
        bad_path = self._write("bad.json", bad)
        os.makedirs(os.path.join(self.root, "c-model"))
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_file.import_profile({"root": self.root, "name": "c-model", "source": bad_path})
        self.assertFalse(os.path.exists(os.path.join(self.root, "c-model", "profile.json")))
        # 保存済みの profile.json に token の鍵があっても、書き出しは拒否する
        with open(os.path.join(self.root, "a-model", "profile.json"), "w", encoding="utf-8") as f:
            json.dump(bad, f)
        with self.assertRaises(learn_files.LearnFilesError):
            profile_file.export_profile({"root": self.root, "name": "a-model", "dest": self.dest})
        self.assertFalse(os.path.exists(os.path.join(self.dest, "profile.json")))

    # {"責務":{"test_existing_profile_is_not_overwritten":"書き出し先・取り込み先に既に profile.json があれば、上書きせず拒否する"},"引数":{},"戻り値":"なし"}
    def test_existing_profile_is_not_overwritten(self):
        target = os.path.join(self.dest, "profile.json")
        with open(target, "w", encoding="utf-8") as f:
            f.write('{"threads": 1}')
        with self.assertRaises(profile_file.ProfileFileError):
            profile_file.export_profile({"root": self.root, "name": "a-model", "dest": self.dest})
        with open(target, encoding="utf-8") as f:
            self.assertEqual(f.read(), '{"threads": 1}')
        # 取り込み先（成果物）に既にある時も、元の設定を変えない
        src = self._write("src.json", {"threads": 8})
        with self.assertRaises(profile_file.ProfileFileError):
            profile_file.import_profile({"root": self.root, "name": "a-model", "source": src})
        loaded = profile_store.load_profile({"root": self.root, "name": "a-model"})
        self.assertEqual(loaded["profile"], self.profile)

    # {"責務":{"test_unknown_keys_are_refused_on_import":"未知の鍵を含む取り込みは拒否し、何も作らない"},"引数":{},"戻り値":"なし"}
    def test_unknown_keys_are_refused_on_import(self):
        os.makedirs(os.path.join(self.root, "d-model"))
        src = self._write("unknown.json", {"threads": 2, "unknown_key": 1})
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_file.import_profile({"root": self.root, "name": "d-model", "source": src})
        self.assertFalse(os.path.exists(os.path.join(self.root, "d-model", "profile.json")))

    # {"責務":{"test_ops_are_registered":"二つの op が学習画面の許可リストと trainer.OPS に入っている"},"引数":{},"戻り値":"なし"}
    def test_ops_are_registered(self):
        self.assertIn("profile_export", serve_main.LEARN_OPS)
        self.assertIn("profile_import", serve_main.LEARN_OPS)
        self.assertIs(trainer.OPS["profile_export"], profile_file.profile_export_op)
        self.assertIs(trainer.OPS["profile_import"], profile_file.profile_import_op)


if __name__ == "__main__":
    unittest.main()
