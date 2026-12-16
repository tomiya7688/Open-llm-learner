# 層の連番シャードの stale 判定（shard_stale）の試験（U4905）。外部接続・GPU は使わない。
# {"責務":{"module":"目次のダイジェストと正本の照合、欠けた場合の扱い、不正な入力の拒否を確かめる"}}
import unittest

import shard_stale


# {"責務":{"ShardStaleTest":"is_stale の試験"}}
class ShardStaleTest(unittest.TestCase):
    # {"責務":{"test_same_digest_is_not_stale":"目次と正本のダイジェストが一致すれば stale でない"}}
    def test_same_digest_is_not_stale(self):
        manifest = {"source_digest": "abc123"}
        self.assertFalse(shard_stale.is_stale(manifest, "abc123"))

    # {"責務":{"test_different_digest_is_stale":"ダイジェストが違えば stale と判定する"}}
    def test_different_digest_is_stale(self):
        manifest = {"source_digest": "abc123"}
        self.assertTrue(shard_stale.is_stale(manifest, "abc124"))

    # {"責務":{"test_case_sensitive_comparison":"大文字小文字の違いも別のダイジェストとして stale にする"}}
    def test_case_sensitive_comparison(self):
        manifest = {"source_digest": "ABC123"}
        self.assertTrue(shard_stale.is_stale(manifest, "abc123"))

    # {"責務":{"test_missing_digest_in_manifest_is_stale":"目次に source_digest が無ければ照合できないので stale とする"}}
    def test_missing_digest_in_manifest_is_stale(self):
        self.assertTrue(shard_stale.is_stale({"format": "open-llm-learner.layer-shards"}, "abc123"))

    # {"責務":{"test_manifest_not_dict_raises":"目次が dict でなければ ValueError になる"}}
    def test_manifest_not_dict_raises(self):
        with self.assertRaises(ValueError):
            shard_stale.is_stale(["abc123"], "abc123")

    # {"責務":{"test_empty_source_digest_raises":"正本のダイジェストが空や文字列でない時は ValueError になる"}}
    def test_empty_source_digest_raises(self):
        with self.assertRaises(ValueError):
            shard_stale.is_stale({"source_digest": "abc"}, "")
        with self.assertRaises(ValueError):
            shard_stale.is_stale({"source_digest": "abc"}, None)

    # {"責務":{"test_non_string_manifest_digest_raises":"目次の source_digest が文字列でなければ ValueError になる"}}
    def test_non_string_manifest_digest_raises(self):
        with self.assertRaises(ValueError):
            shard_stale.is_stale({"source_digest": 123}, "abc")


if __name__ == "__main__":
    unittest.main()
