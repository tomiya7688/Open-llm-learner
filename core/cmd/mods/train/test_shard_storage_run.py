# shard_storage_run（U5104）の試験。標準ライブラリの unittest だけを使う。試験は一時ディレクトリだけに書く。
# {"責務":{"module":"派生の実ファイルだけを古い順に消し、正本と目次のシャードは消さず、目次に消した番号を記録することを試験する"}}
import json
import os
import tempfile
import unittest

import shard_storage_run
import shard_write


class EnforceStorageLimitTest(unittest.TestCase):
    # {"責務":{"EnforceStorageLimitTest":"容量上限の実行で消すもの・消さないもの・不足の報告・不正な名前の拒否を一時ディレクトリで試験する"}}

    # 試験の前に、正本の 3 シャードと、派生の 2 ファイル（各 10 バイト）を用意する
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = os.path.join(self._tmp.name, "out")
        layers = [("embed", {"w": b"e" * 10}), ("layer0", {"w": b"l" * 12}), ("head", {"w": b"h" * 4})]
        self.manifest = shard_write.write_layer_shards(self.dir, layers, {"arch": "gru"}, "digest-1", use_torch=False)
        self.shard_files = [s["filename"] for s in self.manifest["shards"]]
        self.derived = ["00101.cache", "00102.cache"]
        for name in self.derived:
            with open(os.path.join(self.dir, name), "wb") as f:
                f.write(b"d" * 10)

    # 試験の後に一時ディレクトリを消す
    def tearDown(self):
        self._tmp.cleanup()

    # 試験名: deletes_oldest_derived_until_limit_is_met
    def test_deletes_oldest_derived_until_limit_is_met(self):
        # 派生の合計は 20 バイトで上限は 10 バイト。古い番号の 00101 だけを消せば足りる
        result = shard_storage_run.enforce_storage_limit(
            self.dir, self.derived, max_derived_bytes=10, min_free_bytes=0, free_bytes=10**9)
        self.assertEqual(result["deleted"], ["00101.cache"])
        self.assertEqual(result["freed_bytes"], 10)
        self.assertEqual(result["shortage_bytes"], 0)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "00101.cache")))
        self.assertTrue(os.path.exists(os.path.join(self.dir, "00102.cache")))

    # 試験名: never_deletes_source_and_manifest_shards
    def test_never_deletes_source_and_manifest_shards(self):
        # 上限を 0 にして派生を全部消させても、目次のシャードは残り、目次の shards の並びは変わらない
        result = shard_storage_run.enforce_storage_limit(
            self.dir, self.derived, max_derived_bytes=0, min_free_bytes=0, free_bytes=10**9)
        self.assertEqual(result["deleted"], ["00101.cache", "00102.cache"])
        for name in self.shard_files:
            self.assertTrue(os.path.isfile(os.path.join(self.dir, name)))
        with open(os.path.join(self.dir, "manifest.json"), encoding="utf-8") as f:
            saved = json.load(f)
        self.assertEqual([s["filename"] for s in saved["shards"]], self.shard_files)
        # 消した番号は目次に記録される
        self.assertEqual(saved["evicted"], ["00101", "00102"])

    # 試験名: reports_shortage_when_no_derived_candidate_is_left
    def test_reports_shortage_when_no_derived_candidate_is_left(self):
        # 派生が無い時は何も消せず、足りないバイト数を返す。目次は変わらない
        result = shard_storage_run.enforce_storage_limit(
            self.dir, [], max_derived_bytes=0, min_free_bytes=100, free_bytes=40)
        self.assertEqual(result["deleted"], [])
        self.assertEqual(result["shortage_bytes"], 60)
        with open(os.path.join(self.dir, "manifest.json"), encoding="utf-8") as f:
            self.assertNotIn("evicted", json.load(f))

    # 試験名: free_space_shortage_drives_deletion
    def test_free_space_shortage_drives_deletion(self):
        # 空きが下限を 30 バイト下回る。派生の 2 件（20 バイト）を消しても 10 バイト足りない
        result = shard_storage_run.enforce_storage_limit(
            self.dir, self.derived, max_derived_bytes=10**6, min_free_bytes=100, free_bytes=70)
        self.assertEqual(result["deleted"], ["00101.cache", "00102.cache"])
        self.assertEqual(result["shortage_bytes"], 10)

    # 試験名: rejects_invalid_derived_names_and_number_conflicts
    def test_rejects_invalid_derived_names_and_number_conflicts(self):
        # 番号が 5 桁でない名前、目次と同じ番号の派生は ValueError にする
        with self.assertRaises(ValueError):
            shard_storage_run.enforce_storage_limit(self.dir, ["abc.cache"], 0, 0, 0)
        with self.assertRaises(ValueError):
            shard_storage_run.enforce_storage_limit(self.dir, ["00001.cache"], 0, 0, 0)
        with self.assertRaises(ValueError):
            shard_storage_run.enforce_storage_limit(self.dir, ["00999.cache"], 0, 0, 0)


if __name__ == "__main__":
    unittest.main()
