# shard_atomic_write（U4903）の試験。標準ライブラリの unittest だけを使う。試験は一時ディレクトリだけに書く。
# {"責務":{"module":"*.partial を経由した置き換え、失敗時の後始末、入力の検査を試験する"}}
import os
import tempfile
import unittest

from shard_atomic_write import atomic_write_shard


class AtomicWriteShardTest(unittest.TestCase):
    # {"責務":{"AtomicWriteShardTest":"atomic_write_shard の置き換えと失敗時の後始末を一時ディレクトリで試験する"}}

    # 試験の前に一時ディレクトリを作る
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = self._tmp.name

    # 試験の後に一時ディレクトリを消す
    def tearDown(self):
        self._tmp.cleanup()

    # 試験名: writes_bytes_and_leaves_no_partial
    def test_writes_bytes_and_leaves_no_partial(self):
        # bytes を書けば正式な名前に内容が残り、一時ファイルは残らない
        path = os.path.join(self.dir, "00001.safetensors")
        atomic_write_shard(path, b"hello")
        with open(path, "rb") as f:
            self.assertEqual(f.read(), b"hello")
        self.assertEqual(os.listdir(self.dir), ["00001.safetensors"])

    # 試験名: callable_content_is_written_to_temp_file
    def test_callable_content_is_written_to_temp_file(self):
        # 関数で書く場合も、一時ファイルに書いてから正式な名前になる
        path = os.path.join(self.dir, "00002.safetensors")

        def writer(f):
            # 書き込み途中では正式な名前がまだ無いことを確かめる
            self.assertFalse(os.path.exists(path))
            f.write(b"part-1")
            f.write(b"part-2")

        atomic_write_shard(path, writer)
        with open(path, "rb") as f:
            self.assertEqual(f.read(), b"part-1part-2")
        self.assertFalse(os.path.exists(path + ".partial"))

    # 試験名: failure_removes_partial_and_keeps_old_file
    def test_failure_removes_partial_and_keeps_old_file(self):
        # 書き込みの途中で失敗したら、一時ファイルを消し、既存の正式なファイルも変えない
        path = os.path.join(self.dir, "00003.safetensors")
        atomic_write_shard(path, b"old")

        def broken(f):
            f.write(b"new-but-broken")
            raise RuntimeError("disk gone")

        with self.assertRaises(RuntimeError):
            atomic_write_shard(path, broken)
        with open(path, "rb") as f:
            self.assertEqual(f.read(), b"old")
        self.assertEqual(sorted(os.listdir(self.dir)), ["00003.safetensors"])

    # 試験名: invalid_target_or_content_raises_value_error
    def test_invalid_target_or_content_raises_value_error(self):
        # 空の名前、.partial で終わる名前、対応していない内容の型は ValueError になる
        with self.assertRaises(ValueError):
            atomic_write_shard("", b"x")
        with self.assertRaises(ValueError):
            atomic_write_shard(os.path.join(self.dir, "a.partial"), b"x")
        with self.assertRaises(ValueError):
            atomic_write_shard(os.path.join(self.dir, "b.bin"), 123)
        self.assertEqual(os.listdir(self.dir), [])

    # 試験名: stale_partial_is_overwritten_on_next_write
    def test_stale_partial_is_overwritten_on_next_write(self):
        # 前回の中断で残った .partial は、次の書き込みで上書きされて正式な名前になる
        path = os.path.join(self.dir, "00004.safetensors")
        with open(path + ".partial", "wb") as f:
            f.write(b"stale-garbage")
        atomic_write_shard(path, b"fresh")
        with open(path, "rb") as f:
            self.assertEqual(f.read(), b"fresh")
        self.assertFalse(os.path.exists(path + ".partial"))


if __name__ == "__main__":
    unittest.main()
