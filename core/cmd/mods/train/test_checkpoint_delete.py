# 途中経過（checkpoint.pt）の削除の試験（W35）。一時フォルダと一時の監査記録だけを使う。
# {"責務":{"test_checkpoint_delete":"途中経過だけを消し、フォルダの外・記号リンクの先は消さない"},
#  "処理":["成果物の中の checkpoint.pt は消え、フォルダと他のファイルは残る","フォルダの外の checkpoint.pt を指すリンク（ディレクトリのリンクを含む）は拒否し、外は消さない","確認なし・監査記録なしでは消さない"],
#  "引数":{},"戻り値":"なし","副作用":"一時フォルダを使う"}
import os
import tempfile
import unittest

import artifact_delete


# {"責務":{"CheckpointDeleteTest":"途中経過の削除（artifact_delete_file）の試験"},"引数":{},"戻り値":{},"副作用":{}}
class CheckpointDeleteTest(unittest.TestCase):
    # {"責務":{"setUp":"成果物フォルダ・外の作業場所・監査記録の一時ファイルを作る"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.join(self.tmp.name, "models")
        self.folder = os.path.join(self.root, "run-1")
        os.makedirs(self.folder)
        self.ckpt = os.path.join(self.folder, "checkpoint.pt")
        self._write(self.ckpt, "ckpt-bytes")
        self.weights = os.path.join(self.folder, "model.bin")
        self._write(self.weights, "weights")
        # フォルダの外。記号リンクの先として使う
        self.outside_dir = os.path.join(self.tmp.name, "outside")
        os.makedirs(self.outside_dir)
        self.outside = os.path.join(self.outside_dir, "checkpoint.pt")
        self._write(self.outside, "keep-me")
        self.audit = os.path.join(self.tmp.name, "audit.jsonl")
        self.env = {"OLL_SERVE_AUDIT_LOG": self.audit, "OLL_AUDIT_USER": "alice"}

    # {"責務":{"_write":"文字列をファイルに書く"},"引数":{"path":"書く先","text":"内容"},"戻り値":"なし","副作用":{"ファイル":"path を作る"}}
    def _write(self, path, text):
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    # {"責務":{"_read":"ファイルの中身を読む（閉じ忘れを防ぐ）"},"引数":{"path":"読むファイル"},"戻り値":{"text":"中身"},"副作用":{}}
    def _read(self, path):
        with open(path, encoding="utf-8") as f:
            return f.read()

    # {"責務":{"_req":"途中経過の削除の要求を作る"},"引数":{"path":"相対パス","confirm":"確認の値"},"戻り値":{"req":"要求の辞書"}}
    def _req(self, path="checkpoint.pt", confirm=True):
        req = {"root": self.root, "name": "run-1", "path": path}
        if confirm is not None:
            req["confirm"] = confirm
        return req

    # {"責務":{"test_removes_only_checkpoint_inside_folder":"成果物の中の checkpoint.pt だけが消え、フォルダと他のファイルと監査記録の一行は残る"},"引数":{},"戻り値":"なし"}
    def test_removes_only_checkpoint_inside_folder(self):
        result = artifact_delete.delete_artifact_file(self._req(), environ=self.env)
        self.assertEqual(result["path"], "checkpoint.pt")
        self.assertEqual(result["freed_bytes"], len("ckpt-bytes"))
        self.assertFalse(os.path.exists(self.ckpt))
        self.assertTrue(os.path.isdir(self.folder))
        self.assertTrue(os.path.isfile(self.weights))
        with open(self.audit, encoding="utf-8") as f:
            self.assertEqual(len(f.read().splitlines()), 1)

    # {"責務":{"test_symlink_to_outside_checkpoint_is_refused":"フォルダの外の checkpoint.pt を指すファイルのリンクは消さず拒否する"},"引数":{},"戻り値":"なし"}
    def test_symlink_to_outside_checkpoint_is_refused(self):
        os.remove(self.ckpt)
        os.symlink(self.outside, self.ckpt)
        with self.assertRaises(artifact_delete.ArtifactDeleteError):
            artifact_delete.delete_artifact_file(self._req(), environ=self.env)
        self.assertTrue(os.path.islink(self.ckpt))
        self.assertEqual(self._read(self.outside), "keep-me")

    # {"責務":{"test_directory_symlink_escape_is_refused":"フォルダの中のディレクトリのリンクが外を指す時、その先の checkpoint.pt は消さず拒否する"},"引数":{},"戻り値":"なし"}
    def test_directory_symlink_escape_is_refused(self):
        os.remove(self.ckpt)
        link_dir = os.path.join(self.folder, "linked")
        os.symlink(self.outside_dir, link_dir)
        with self.assertRaises(artifact_delete.ArtifactDeleteError):
            artifact_delete.delete_artifact_file(self._req(path="linked/checkpoint.pt"), environ=self.env)
        self.assertEqual(self._read(self.outside), "keep-me")
        self.assertFalse(os.path.exists(self.audit))

    # {"責務":{"test_outside_path_and_missing_confirm_never_delete":"絶対パス・.. ・確認なし・監査記録なしでは何も消さない"},"引数":{},"戻り値":"なし"}
    def test_outside_path_and_missing_confirm_never_delete(self):
        for path in (self.outside, "../outside/checkpoint.pt", "../../etc/passwd"):
            with self.assertRaises(artifact_delete.ArtifactDeleteError):
                artifact_delete.delete_artifact_file(self._req(path=path), environ=self.env)
        with self.assertRaises(artifact_delete.ArtifactDeleteError):
            artifact_delete.delete_artifact_file(self._req(confirm=None), environ=self.env)
        with self.assertRaises(artifact_delete.ArtifactDeleteError):
            artifact_delete.delete_artifact_file(self._req(), environ={})
        self.assertTrue(os.path.isfile(self.ckpt))
        self.assertEqual(self._read(self.outside), "keep-me")


if __name__ == "__main__":
    unittest.main()
