# shard_read（U5102）の試験。標準ライブラリの unittest だけを使う。試験は一時ディレクトリだけに書く。
# {"責務":{"module":"目次の順の 1 件ずつの読み込み、sha256 の検査、writing や目次の欠落の拒否を試験する"}}
import os
import tempfile
import unittest

import shard_read
import shard_write
from shard_manifest import build_manifest


class ReadShardsTest(unittest.TestCase):
    # {"責務":{"ReadShardsTest":"read_shards の順序、1 件ずつの返却、改ざんの検出、対象外の拒否を一時ディレクトリで試験する"}}

    # 試験の前に、3 層を complete の目次付きで一時ディレクトリに書いておく
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = os.path.join(self._tmp.name, "out")
        self.layers = [
            ("embed", {"w": b"e" * 10}),
            ("layer0", {"w": b"l" * 12}),
            ("head", {"w": b"h" * 4}),
        ]
        shard_write.write_layer_shards(self.dir, self.layers, {"arch": "gru"}, "digest-1", use_torch=False)

    # 試験の後に一時ディレクトリを消す
    def tearDown(self):
        self._tmp.cleanup()

    # 試験名: yields_shards_in_manifest_order_one_by_one
    def test_yields_shards_in_manifest_order_one_by_one(self):
        # 目次の順に、1 件ずつ dict として返る（生成器なので、すぐには全件を読まない）
        gen = shard_read.read_shards(self.dir)
        first = next(gen)
        self.assertEqual(first["number"], "00001")
        self.assertEqual(first["layer"], "embed")
        self.assertEqual(first["data"], shard_write.encode_layer(self.layers[0][1], use_torch=False))
        rest = list(gen)
        self.assertEqual([s["number"] for s in rest], ["00002", "00003"])

    # 試験名: corrupted_shard_raises_value_error
    def test_corrupted_shard_raises_value_error(self):
        # 2 番目のシャードの中身を、同じ大きさのまま書き換えると、その時点で ValueError になる
        path = os.path.join(self.dir, "00002.safetensors")
        with open(path, "rb") as f:
            data = bytearray(f.read())
        data[-1] ^= 0xFF
        with open(path, "wb") as f:
            f.write(bytes(data))
        gen = shard_read.read_shards(self.dir)
        next(gen)
        with self.assertRaises(ValueError):
            next(gen)

    # 試験名: writing_manifest_is_rejected_at_call_time
    def test_writing_manifest_is_rejected_at_call_time(self):
        # status が writing の目次は読み込み対象にならず、呼び出し時に ValueError になる
        plan = [{"number": "00001", "filename": "00001.safetensors", "layer": "embed",
                 "part": 1, "parts": 1, "bytes": 1}]
        writing = build_manifest(plan, "digest-1", {"arch": "gru"}, {}, status="writing")
        shard_write.write_manifest_file(self.dir, writing)
        with self.assertRaises(ValueError):
            shard_read.read_shards(self.dir)

    # 試験名: missing_manifest_is_rejected
    def test_missing_manifest_is_rejected(self):
        # 目次の無いフォルダ、空のフォルダ指定は ValueError になる
        empty = os.path.join(self._tmp.name, "empty")
        os.makedirs(empty)
        with self.assertRaises(ValueError):
            shard_read.read_shards(empty)
        with self.assertRaises(ValueError):
            shard_read.read_shards("")

    # 試験名: missing_shard_file_raises_value_error
    def test_missing_shard_file_raises_value_error(self):
        # 目次にあるシャードのファイルが消えていれば、そのシャードを読んだ時に ValueError になる
        os.remove(os.path.join(self.dir, "00003.safetensors"))
        gen = shard_read.read_shards(self.dir)
        next(gen)
        next(gen)
        with self.assertRaises(ValueError):
            next(gen)


if __name__ == "__main__":
    unittest.main()
