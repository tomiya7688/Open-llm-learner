# shard_manifest（U4902）の試験。標準ライブラリの unittest だけを使う。一時ディレクトリだけに書く。
# {"責務":{"module":"目次の作成、番号の順の検査、sha256 の形と実ファイルとの照合を試験する"}}
import hashlib
import os
import tempfile
import unittest

from shard_manifest import build_manifest, sha256_file, verify_manifest
from shard_plan import plan_shards


# {"責務":{"_digest":"試験用に文字列から sha256 の 16 進を作る"},"引数":{"text":"ハッシュする文字列"},"戻り値":{"digest":"小文字 16 進 64 桁"}}
def _digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class ShardManifestTest(unittest.TestCase):
    # {"責務":{"ShardManifestTest":"目次の作成、検査、実ファイルとの照合を一時ディレクトリで試験する"}}

    # 試験の前に、一時ディレクトリと 2 つのシャードの計画を用意する
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = self._tmp.name
        self.plan = plan_shards([("embed", 4), ("layer0", 6)])
        self.bodies = {"00001.safetensors": b"embed-bytes", "00002.safetensors": b"layer-bytes"}

    # 試験の後に一時ディレクトリを消す
    def tearDown(self):
        self._tmp.cleanup()

    # 試験名: build_manifest_has_fields_in_design_order
    def test_build_manifest_has_fields_in_design_order(self):
        # 目次は設計書の項目を持ち、シャードは番号の順に並ぶ
        hashes = {f: _digest(f) for f in self.bodies}
        m = build_manifest(self.plan, "digest-1", {"arch": "gru"}, hashes, status="complete")
        self.assertEqual(m["format"], "open-llm-learner.layer-shards")
        self.assertEqual(m["version"], 1)
        self.assertEqual(m["status"], "complete")
        self.assertEqual([s["number"] for s in m["shards"]], ["00001", "00002"])
        self.assertEqual(m["shards"][1]["sha256"], _digest("00002.safetensors"))
        self.assertIsNone(m["shards"][0]["dtype"])
        verify_manifest(m)

    # 試験名: verify_manifest_rejects_wrong_number_order
    def test_verify_manifest_rejects_wrong_number_order(self):
        # 番号が 00001 から連続していなければ ValueError になる
        m = build_manifest(self.plan, "digest-1", {}, {}, status="writing")
        m["shards"][0], m["shards"][1] = m["shards"][1], m["shards"][0]
        with self.assertRaises(ValueError):
            verify_manifest(m)

    # 試験名: verify_manifest_detects_hash_mismatch_on_disk
    def test_verify_manifest_detects_hash_mismatch_on_disk(self):
        # 実ファイルの内容が目次の sha256 と違えば ValueError、一致すれば通る
        for name, body in self.bodies.items():
            with open(os.path.join(self.dir, name), "wb") as f:
                f.write(body)
        hashes = {n: sha256_file(os.path.join(self.dir, n)) for n in self.bodies}
        m = build_manifest(self.plan, "digest-1", {}, hashes, status="complete")
        self.assertEqual(verify_manifest(m, self.dir), {"count": 2})

        with open(os.path.join(self.dir, "00002.safetensors"), "wb") as f:
            f.write(b"tampered")
        with self.assertRaises(ValueError):
            verify_manifest(m, self.dir)

    # 試験名: invalid_sha256_and_status_raise_value_error
    def test_invalid_sha256_and_status_raise_value_error(self):
        # sha256 の形が違う、complete で未記録がある、status が不正なら ValueError になる
        with self.assertRaises(ValueError):
            build_manifest(self.plan, "digest-1", {}, {"00001.safetensors": "ABC"}, status="writing")
        with self.assertRaises(ValueError):
            build_manifest(self.plan, "digest-1", {}, {}, status="complete")
        with self.assertRaises(ValueError):
            build_manifest(self.plan, "digest-1", {}, {}, status="broken")
        with self.assertRaises(ValueError):
            build_manifest(self.plan, "", {}, {})

    # 試験名: writing_manifest_allows_unrecorded_shards
    def test_writing_manifest_allows_unrecorded_shards(self):
        # 書き込み中の目次では、まだ書いていないシャードの sha256 を null にできる
        m = build_manifest(self.plan, "digest-1", {}, {"00001.safetensors": _digest("x")}, status="writing")
        self.assertIsNone(m["shards"][1]["sha256"])
        self.assertEqual(verify_manifest(m), {"count": 2})

    # 試験名: missing_file_raises_value_error
    def test_missing_file_raises_value_error(self):
        # 目次にあるファイルが無ければ、照合は ValueError になる
        m = build_manifest(self.plan, "digest-1", {}, {n: _digest(n) for n in self.bodies}, status="complete")
        with self.assertRaises(ValueError):
            verify_manifest(m, self.dir)


if __name__ == "__main__":
    unittest.main()
