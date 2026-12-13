# 成果物の持ち運びの試験（U1204・O6）。一時フォルダだけを使う。
# {"責務":{"test_artifact_bundle":"書き出しと取り込みの往復・sha256 が違えば何も置かず拒否する"},
#  "処理":["書き出しは全ファイルと manifest を一つのフォルダにまとめる","取り込んだ成果物は元と同じ内容になる","sha256 が違えば、何も置かず拒否する（一時フォルダも残さない）","既存の取り込み先・既存の書き出し先は上書きしない"],
#  "引数":{},"戻り値":"なし","副作用":"一時フォルダを使う"}
import hashlib
import os
import tempfile
import unittest

import artifact_bundle
import learn_files


# {"責務":{"ArtifactBundleTest":"書き出しと取り込みの単体試験"},"引数":{},"戻り値":{},"副作用":{}}
class ArtifactBundleTest(unittest.TestCase):
    # {"責務":{"setUp":"成果物フォルダを作り、書き出しと取り込みの置き場を用意する"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.join(self.tmp.name, "models")
        self.folder = os.path.join(self.root, "a-model")
        os.makedirs(os.path.join(self.folder, "sub"))
        self._write(os.path.join(self.folder, "model.pt"), b"weights")
        self._write(os.path.join(self.folder, "sub", "cfg.json"), b'{"a": 1}')
        self.bundle = os.path.join(self.tmp.name, "bundle")
        self.other_root = os.path.join(self.tmp.name, "other")
        os.makedirs(self.other_root)

    # {"責務":{"_write":"バイト列をファイルへ書く"},"引数":{"path":"パス","data":"バイト列"},"戻り値":"なし","副作用":{"ファイル":"書く"}}
    def _write(self, path, data):
        with open(path, "wb") as f:
            f.write(data)

    # {"責務":{"test_export_then_import_round_trips":"書き出した bundle を別の置き場へ取り込むと、全ファイルが同じ内容で置かれる"},"引数":{},"戻り値":"なし"}
    def test_export_then_import_round_trips(self):
        r = artifact_bundle.export_bundle({"root": self.root, "name": "a-model", "dest": self.bundle})
        self.assertEqual(r["count"], 2)
        self.assertTrue(os.path.isfile(os.path.join(self.bundle, artifact_bundle.BUNDLE_MANIFEST)))
        imported = artifact_bundle.import_bundle({"bundle": self.bundle, "root": self.other_root, "name": "copy"})
        self.assertEqual(imported["count"], 2)
        dst = os.path.join(self.other_root, "copy")
        with open(os.path.join(dst, "model.pt"), "rb") as f:
            self.assertEqual(f.read(), b"weights")
        with open(os.path.join(dst, "sub", "cfg.json"), "rb") as f:
            self.assertEqual(f.read(), b'{"a": 1}')
        self.assertEqual(sorted(os.listdir(self.other_root)), ["copy"])

    # {"責務":{"test_bad_sha256_places_nothing":"一つでも sha256 が違えば何も置かず拒否し、一時フォルダも残さない"},"引数":{},"戻り値":"なし"}
    def test_bad_sha256_places_nothing(self):
        artifact_bundle.export_bundle({"root": self.root, "name": "a-model", "dest": self.bundle})
        self._write(os.path.join(self.bundle, "sub", "cfg.json"), b"tampered")
        with self.assertRaises(learn_files.LearnFilesError):
            artifact_bundle.import_bundle({"bundle": self.bundle, "root": self.other_root, "name": "copy"})
        self.assertEqual(os.listdir(self.other_root), [])

    # {"責務":{"test_manifest_hash_mismatch_is_refused":"manifest 側の sha256 を書き換えても、検査で拒否して何も置かない"},"引数":{},"戻り値":"なし"}
    def test_manifest_hash_mismatch_is_refused(self):
        artifact_bundle.export_bundle({"root": self.root, "name": "a-model", "dest": self.bundle})
        import json
        mp = os.path.join(self.bundle, artifact_bundle.BUNDLE_MANIFEST)
        with open(mp, encoding="utf-8") as f:
            manifest = json.load(f)
        manifest["files"][0]["sha256"] = hashlib.sha256(b"other").hexdigest()
        with open(mp, "w", encoding="utf-8") as f:
            json.dump(manifest, f)
        with self.assertRaises(learn_files.LearnFilesError):
            artifact_bundle.import_bundle({"bundle": self.bundle, "root": self.other_root, "name": "copy"})
        self.assertEqual(os.listdir(self.other_root), [])

    # {"責務":{"test_existing_targets_are_not_overwritten":"既存の書き出し先・取り込み先は上書きせず拒否する"},"引数":{},"戻り値":"なし"}
    def test_existing_targets_are_not_overwritten(self):
        os.makedirs(self.bundle)
        with self.assertRaises(learn_files.LearnFilesError):
            artifact_bundle.export_bundle({"root": self.root, "name": "a-model", "dest": self.bundle})
        artifact_bundle.export_bundle({"root": self.root, "name": "a-model", "dest": os.path.join(self.tmp.name, "b2")})
        os.makedirs(os.path.join(self.other_root, "copy"))
        with self.assertRaises(learn_files.LearnFilesError):
            artifact_bundle.import_bundle({"bundle": os.path.join(self.tmp.name, "b2"), "root": self.other_root, "name": "copy"})


if __name__ == "__main__":
    unittest.main()
