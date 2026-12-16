# shard_resume（U4904）の試験。標準ライブラリの unittest だけを使う。試験は一時ディレクトリだけに書く。
# {"責務":{"module":"writing の目次と実ファイルの照合、残すものと作り直すものの分け方、対象外の status の拒否を試験する"}}
import os
import tempfile
import unittest

from shard_manifest import build_manifest, sha256_file
from shard_plan import plan_shards
from shard_resume import decide_resume


class DecideResumeTest(unittest.TestCase):
    # {"責務":{"DecideResumeTest":"decide_resume の分類と拒否する入力を一時ディレクトリで試験する"}}

    # 試験の前に、3 シャードの writing 目次と、番号 1 だけ書いた状態のフォルダを用意する
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = self._tmp.name
        self.plan = plan_shards([("embed", 3), ("layer0", 3), ("head", 3)])
        self.names = [p["filename"] for p in self.plan]
        # 1 番目だけ正しく書けた状態を作る（書き込み途中で止まった想定）
        with open(os.path.join(self.dir, self.names[0]), "wb") as f:
            f.write(b"aaa")

    # 試験の後に一時ディレクトリを消す
    def tearDown(self):
        self._tmp.cleanup()

    # 目次を作る。sha256 は引数で指定し、None は未記録として扱う
    def _manifest(self, hashes, status="writing"):
        return build_manifest(self.plan, "digest-1", {"arch": "gru"}, hashes, status=status)

    # 試験名: matching_shard_is_kept_and_missing_is_rebuilt
    def test_matching_shard_is_kept_and_missing_is_rebuilt(self):
        # 記録と一致する 1 番目は残し、書かれていない 2 番目と 3 番目は作り直す
        good = sha256_file(os.path.join(self.dir, self.names[0]))
        m = self._manifest({self.names[0]: good, self.names[1]: "0" * 64, self.names[2]: "1" * 64})
        result = decide_resume(m, self.dir)
        self.assertEqual(result["keep"], ["00001"])
        self.assertEqual(result["rebuild"], ["00002", "00003"])
        self.assertEqual(result["reasons"], {"00002": "missing", "00003": "missing"})

    # 試験名: mismatched_hash_is_rebuilt
    def test_mismatched_hash_is_rebuilt(self):
        # 記録と実ファイルの sha256 が違えば、そのシャードは作り直す
        # 2 番目はファイルはあるが目次に記録が無い、という場合を作る
        with open(os.path.join(self.dir, self.names[1]), "wb") as f:
            f.write(b"bbb")
        m = self._manifest({self.names[0]: "2" * 64, self.names[1]: None, self.names[2]: None})
        result = decide_resume(m, self.dir)
        self.assertEqual(result["keep"], [])
        self.assertEqual(result["rebuild"], ["00001", "00002", "00003"])
        self.assertEqual(result["reasons"]["00001"], "mismatch")
        self.assertEqual(result["reasons"]["00002"], "unrecorded")

    # 試験名: complete_manifest_is_rejected
    def test_complete_manifest_is_rejected(self):
        # status が complete の目次は再開の対象ではないので ValueError になる
        good = sha256_file(os.path.join(self.dir, self.names[0]))
        m = self._manifest({self.names[0]: good, self.names[1]: "0" * 64, self.names[2]: "1" * 64}, status="complete")
        with self.assertRaises(ValueError):
            decide_resume(m, self.dir)

    # 試験名: invalid_inputs_raise_value_error
    def test_invalid_inputs_raise_value_error(self):
        # フォルダが空の文字列、目次が dict でない、番号が崩れている場合は ValueError になる
        m = self._manifest({})
        with self.assertRaises(ValueError):
            decide_resume(m, "")
        with self.assertRaises(ValueError):
            decide_resume(["not", "a", "dict"], self.dir)
        m["shards"][0]["number"] = "00009"
        with self.assertRaises(ValueError):
            decide_resume(m, self.dir)

    # 試験名: partial_files_are_not_kept
    def test_partial_files_are_not_kept(self):
        # 一時ファイル（*.partial）は目次に載らないので、結果には現れない
        with open(os.path.join(self.dir, self.names[1] + ".partial"), "wb") as f:
            f.write(b"half")
        m = self._manifest({n: None for n in self.names})
        result = decide_resume(m, self.dir)
        all_numbers = result["keep"] + result["rebuild"]
        self.assertEqual(sorted(all_numbers), ["00001", "00002", "00003"])


if __name__ == "__main__":
    unittest.main()
