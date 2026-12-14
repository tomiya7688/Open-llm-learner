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


# U2603: profile_store の境界値・不正入力の試験（空・型違い・許可されない鍵・上限）。一時フォルダだけを使う。
# {"責務":{"ProfileStoreBoundaryTest":"profile_store の境界値・不正入力（空の設定、型違い、鍵の完全一致、大きさの上限、読込の不正内容、リンク）を確かめる"},
#  "処理":["空の設定と全ての許可された鍵は通る","辞書でない要求・設定、値の型違い、鍵の完全一致の誤りを拒否する","大きさの上限は保存と読込の両方で、ちょうど上限は通り一つ超えは拒否する","不正な内容の profile.json と profile.json のリンクは拒否する","NaN と無限大は保存と読込の両方で拒否し、有限の数は保存できる"],
#  "引数":{},"戻り値":"なし","副作用":"一時フォルダを使う"}
class ProfileStoreBoundaryTest(unittest.TestCase):
    # {"責務":{"setUp":"成果物フォルダを一つ作る"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.join(self.tmp.name, "models")
        os.makedirs(os.path.join(self.root, "a-model"))
        self.folder = os.path.join(self.root, "a-model")
        self.path = os.path.join(self.folder, "profile.json")

    # {"責務":{"_save":"成果物フォルダへ設定を保存する要求を作って保存する"},"引数":{"profile":"設定"},"戻り値":{"result":"保存の結果"},"副作用":{"ファイル":"profile.json を置き換える"}}
    def _save(self, profile):
        return profile_store.save_profile({"root": self.root, "name": "a-model", "profile": profile})

    # {"責務":{"_write_raw":"profile.json へ生のバイト列を書く（不正な内容の試験用）"},"引数":{"data":"書くバイト列"},"戻り値":"なし","副作用":{"ファイル":"profile.json を書く"}}
    def _write_raw(self, data):
        with open(self.path, "wb") as f:
            f.write(data)

    # {"責務":{"test_empty_profile_round_trips":"空の設定は保存でき、読み戻すと空の辞書になる"},"引数":{},"戻り値":"なし"}
    def test_empty_profile_round_trips(self):
        r = self._save({})
        self.assertEqual(r["keys"], [])
        self.assertEqual(profile_store.load_profile({"root": self.root, "name": "a-model"})["profile"], {})

    # {"責務":{"test_every_allowed_key_is_accepted":"許可された鍵は一つずつ全て保存でき、鍵の一覧に載る"},"引数":{},"戻り値":"なし"}
    def test_every_allowed_key_is_accepted(self):
        for key in profile_store.ALLOWED_KEYS:
            self.assertEqual(self._save({key: 1})["keys"], [key])

    # {"責務":{"test_non_dict_request_and_profile_are_refused":"要求が辞書でない時と、設定が辞書でない時（null・文字列・数・配列）は拒否する"},"引数":{},"戻り値":"なし"}
    def test_non_dict_request_and_profile_are_refused(self):
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_store.save_profile(["root"])
        for bad in (None, "threads", 1, ["threads"]):
            with self.assertRaises(profile_store.ProfileStoreError):
                self._save(bad)
        self.assertFalse(os.path.exists(self.path))

    # {"責務":{"test_key_match_is_exact":"許可された鍵と完全に一致しない鍵（大文字・空白・空・数）は未知の鍵として拒否する"},"引数":{},"戻り値":"なし"}
    def test_key_match_is_exact(self):
        for bad in ({"Threads": 1}, {"threads ": 1}, {"": 1}, {1: 1}, {"THREADS": 1}):
            with self.assertRaises(profile_store.ProfileStoreError):
                self._save(bad)

    # {"責務":{"test_token_in_nested_list_is_refused":"リストの中の辞書の token 鍵は拒否し、値の中の token の文字は拒否しない"},"引数":{},"戻り値":"なし"}
    def test_token_in_nested_list_is_refused(self):
        with self.assertRaises(profile_store.ProfileStoreError):
            self._save({"time_window": [{"Access_TOKEN": 1}]})
        r = self._save({"goal": "token"})
        self.assertEqual(r["keys"], ["goal"])

    # {"責務":{"test_non_json_values_are_refused":"JSON にできない値（任意のオブジェクト・バイト列・集合）は拒否する"},"引数":{},"戻り値":"なし"}
    def test_non_json_values_are_refused(self):
        for bad in (object(), b"x", {1, 2}):
            with self.assertRaises(profile_store.ProfileStoreError):
                self._save({"goal": bad})

    # {"責務":{"test_save_size_limit_boundary":"保存する大きさがちょうど上限は通り、一つ超えは拒否して既存の profile.json を残す"},"引数":{},"戻り値":"なし"}
    def test_save_size_limit_boundary(self):
        self._save({"goal": "old"})
        base = len(json.dumps({"goal": ""}, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8"))
        pad = profile_store.MAX_BYTES - base
        self.assertEqual(self._save({"goal": "a" * pad})["keys"], ["goal"])
        with self.assertRaises(profile_store.ProfileStoreError):
            self._save({"goal": "a" * (pad + 1)})
        loaded = profile_store.load_profile({"root": self.root, "name": "a-model"})
        self.assertEqual(loaded["profile"], {"goal": "a" * pad})

    # {"責務":{"test_load_size_limit_boundary":"読込む大きさがちょうど上限は通り、一つ超えは拒否する"},"引数":{},"戻り値":"なし"}
    def test_load_size_limit_boundary(self):
        head, tail = b'{"goal": "', b'"}'
        n = profile_store.MAX_BYTES - len(head) - len(tail)
        self._write_raw(head + b"a" * n + tail)
        self.assertEqual(len(profile_store.load_profile({"root": self.root, "name": "a-model"})["profile"]["goal"]), n)
        self._write_raw(head + b"a" * (n + 1) + tail)
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_store.load_profile({"root": self.root, "name": "a-model"})

    # {"責務":{"test_invalid_profile_contents_are_refused":"空・JSON でない・UTF-8 でない・辞書でない内容の profile.json は読込で拒否する"},"引数":{},"戻り値":"なし"}
    def test_invalid_profile_contents_are_refused(self):
        for raw in (b"", b"not json", b"\xff\xfe{}", b"[1]", b'"threads"', b"1"):
            self._write_raw(raw)
            with self.assertRaises(profile_store.ProfileStoreError):
                profile_store.load_profile({"root": self.root, "name": "a-model"})

    # {"責務":{"test_symlinked_profile_is_refused":"profile.json がリンクの時、保存も読込も拒否する"},"引数":{},"戻り値":"なし"}
    def test_symlinked_profile_is_refused(self):
        other = os.path.join(self.tmp.name, "other.json")
        with open(other, "w", encoding="utf-8") as f:
            json.dump({"threads": 1}, f)
        os.symlink(other, self.path)
        with self.assertRaises(profile_store.ProfileStoreError):
            self._save({"threads": 2})
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_store.load_profile({"root": self.root, "name": "a-model"})

    # {"責務":{"test_bad_root_is_refused":"root が無い・空の時は拒否する"},"引数":{},"戻り値":"なし"}
    def test_bad_root_is_refused(self):
        for req in ({"name": "a-model", "profile": {}}, {"root": "", "name": "a-model", "profile": {}}):
            with self.assertRaises(learn_files.LearnFilesError):
                profile_store.save_profile(req)

    # {"責務":{"test_nan_and_infinity_are_refused":"NaN と正・負の無限大は、保存も読込も ProfileStoreError で拒否し、有限の数は保存できる"},"引数":{},"戻り値":"なし"}
    def test_nan_and_infinity_are_refused(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(profile_store.ProfileStoreError):
                self._save({"goal": bad})
            with self.assertRaises(profile_store.ProfileStoreError):
                self._save({"time_window": [{"nice": bad}]})
        self.assertFalse(os.path.exists(self.path))
        self._write_raw(b'{"nice": NaN}')
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_store.load_profile({"root": self.root, "name": "a-model"})
        self._write_raw(b'{"nice": Infinity}')
        with self.assertRaises(profile_store.ProfileStoreError):
            profile_store.load_profile({"root": self.root, "name": "a-model"})
        self.assertEqual(self._save({"nice": 1.5, "pause": 0.0})["keys"], ["nice", "pause"])


if __name__ == "__main__":
    unittest.main()
