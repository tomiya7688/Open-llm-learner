# 成果物フォルダの中のファイル削除の試験（U1204・O5）。一時フォルダと一時の監査記録だけを使う。
# {"責務":{"test_artifact_delete":"確認なしは拒否・フォルダ外は拒否・成果物の中のファイルは消え監査記録が一行増える"},
#  "処理":["confirm が無い・真偽値でない時は消さない","絶対パス・.. ・リンクは拒否する","成功時はファイルが消え、監査記録が 1 行増える","監査記録の指定が無ければ消さない"],
#  "引数":{},"戻り値":"なし","副作用":"一時フォルダを使う"}
import os
import tempfile
import unittest

import artifact_delete
import learn_files


# {"責務":{"ArtifactDeleteTest":"delete_artifact_file の単体試験"},"引数":{},"戻り値":{},"副作用":{}}
class ArtifactDeleteTest(unittest.TestCase):
    # {"責務":{"setUp":"成果物フォルダ・外のファイル・監査記録の一時ファイルを作る"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.join(self.tmp.name, "models")
        self.folder = os.path.join(self.root, "a-model")
        os.makedirs(os.path.join(self.folder, "sub"))
        self.inside = os.path.join(self.folder, "sub", "log.txt")
        with open(self.inside, "w", encoding="utf-8") as f:
            f.write("0123456789")
        self.outside = os.path.join(self.tmp.name, "outside.txt")
        with open(self.outside, "w", encoding="utf-8") as f:
            f.write("keep")
        self.audit = os.path.join(self.tmp.name, "audit.jsonl")
        self.env = {"OLL_SERVE_AUDIT_LOG": self.audit, "OLL_AUDIT_USER": "alice"}

    # {"責務":{"_req":"削除の要求を作る"},"引数":{"path":"相対パス","confirm":"確認の値"},"戻り値":{"req":"要求の辞書"}}
    def _req(self, path, confirm=True):
        req = {"root": self.root, "name": "a-model", "path": path}
        if confirm is not None:
            req["confirm"] = confirm
        return req

    # {"責務":{"test_without_confirm_never_deletes":"確認が無い・真でない時は何も消さず、監査記録も増えない"},"引数":{},"戻り値":"なし"}
    def test_without_confirm_never_deletes(self):
        for confirm in (None, False, "true", 1):
            with self.assertRaises(learn_files.LearnFilesError):
                artifact_delete.delete_artifact_file(self._req("sub/log.txt", confirm), environ=self.env)
        self.assertTrue(os.path.isfile(self.inside))
        self.assertFalse(os.path.exists(self.audit) and os.path.getsize(self.audit) > 0)

    # {"責務":{"test_outside_paths_are_refused":"絶対パス・.. ・空の区間・バックスラッシュ・リンクを拒否し、外のファイルは残す"},"引数":{},"戻り値":"なし"}
    def test_outside_paths_are_refused(self):
        os.symlink(self.outside, os.path.join(self.folder, "link.txt"))
        for path in (self.outside, "../outside.txt", "sub/../../outside.txt", "a\\b", "", "./", "link.txt"):
            with self.assertRaises(learn_files.LearnFilesError):
                artifact_delete.delete_artifact_file(self._req(path), environ=self.env)
        self.assertTrue(os.path.isfile(self.outside))

    # {"責務":{"test_deletes_file_inside_and_adds_one_audit_line":"成果物の中の通常ファイルが消え、監査記録が一行増える"},"引数":{},"戻り値":"なし"}
    def test_deletes_file_inside_and_adds_one_audit_line(self):
        r = artifact_delete.delete_artifact_file(self._req("sub/log.txt"), environ=self.env)
        self.assertFalse(os.path.exists(self.inside))
        self.assertEqual(r["freed_bytes"], 10)
        self.assertTrue(os.path.isdir(self.folder))
        with open(self.audit, encoding="utf-8") as f:
            lines = [ln for ln in f if ln.strip()]
        self.assertEqual(len(lines), 1)
        self.assertIn('"/ops/artifact_delete_file"', lines[0])
        self.assertNotIn(self.tmp.name, lines[0])

    # {"責務":{"test_no_audit_setting_means_no_delete":"監査記録の指定が無ければ消さない"},"引数":{},"戻り値":"なし"}
    def test_no_audit_setting_means_no_delete(self):
        with self.assertRaises(learn_files.LearnFilesError):
            artifact_delete.delete_artifact_file(self._req("sub/log.txt"), environ={})
        self.assertTrue(os.path.isfile(self.inside))


if __name__ == "__main__":
    unittest.main()
