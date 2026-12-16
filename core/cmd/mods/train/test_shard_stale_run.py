# shard_stale_run（U5105）の試験。標準ライブラリの unittest だけを使う。試験は一時ディレクトリだけに書く。
# {"責務":{"module":"正本のダイジェストの計算、目次との照合による stale 判定、不正な入力の拒否を試験する"}}
import hashlib
import os
import tempfile
import unittest

import shard_stale_run
import shard_write


class StaleRunTest(unittest.TestCase):
    # {"責務":{"StaleRunTest":"正本のダイジェストの計算式と、stale の判定、不正な入力の拒否を一時ディレクトリで試験する"}}

    # 試験の前に、正本の 2 ファイルを作り、そのダイジェストで目次を書いておく
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.src_a = os.path.join(self._tmp.name, "a.bin")
        self.src_b = os.path.join(self._tmp.name, "b.bin")
        self._write(self.src_a, b"weights-a")
        self._write(self.src_b, b"weights-b")
        self.dir = os.path.join(self._tmp.name, "out")
        digest = shard_stale_run.compute_source_digest([self.src_a, self.src_b])
        shard_write.write_layer_shards(
            self.dir, [("embed", {"w": b"e" * 6})], {"arch": "gru"}, digest, use_torch=False)

    # 試験の後に一時ディレクトリを消す
    def tearDown(self):
        self._tmp.cleanup()

    # 正本のファイルを書く補助
    def _write(self, path, data):
        with open(path, "wb") as f:
            f.write(data)

    # 試験名: unchanged_sources_are_not_stale
    def test_unchanged_sources_are_not_stale(self):
        # 正本が変わっていなければ、目次と一致して stale ではない
        result = shard_stale_run.check_stale(self.dir, [self.src_a, self.src_b])
        self.assertFalse(result["stale"])

    # 試験名: changed_source_makes_shards_stale
    def test_changed_source_makes_shards_stale(self):
        # 正本の中身を変えると、ダイジェストが変わって stale になる
        self._write(self.src_b, b"weights-changed")
        result = shard_stale_run.check_stale(self.dir, [self.src_a, self.src_b])
        self.assertTrue(result["stale"])

    # 試験名: digest_is_sha256_of_concatenated_file_digests
    def test_digest_is_sha256_of_concatenated_file_digests(self):
        # ダイジェストは、各ファイルの sha256 の 16 進文字列を順に連結したものの sha256 になる
        parts = []
        for path in (self.src_a, self.src_b):
            with open(path, "rb") as f:
                parts.append(hashlib.sha256(f.read()).hexdigest())
        expected = hashlib.sha256("".join(parts).encode("ascii")).hexdigest()
        self.assertEqual(shard_stale_run.compute_source_digest([self.src_a, self.src_b]), expected)

    # 試験名: digest_depends_on_source_order
    def test_digest_depends_on_source_order(self):
        # 同じファイルでも並びが違えば別の値になるので、作成時と同じ順で渡す必要がある
        forward = shard_stale_run.compute_source_digest([self.src_a, self.src_b])
        backward = shard_stale_run.compute_source_digest([self.src_b, self.src_a])
        self.assertNotEqual(forward, backward)

    # 試験名: rejects_missing_source_and_empty_input
    def test_rejects_missing_source_and_empty_input(self):
        # 正本が無い、列が空、要素が空文字列の時は ValueError にする
        with self.assertRaises(ValueError):
            shard_stale_run.compute_source_digest([os.path.join(self._tmp.name, "none.bin")])
        with self.assertRaises(ValueError):
            shard_stale_run.compute_source_digest([])
        with self.assertRaises(ValueError):
            shard_stale_run.compute_source_digest([""])


if __name__ == "__main__":
    unittest.main()
