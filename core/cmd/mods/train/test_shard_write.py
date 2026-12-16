# shard_write（U5101）の試験。標準ライブラリの unittest だけを使う。試験は一時ディレクトリだけに書く。GPU と外部接続は使わない。
# {"責務":{"module":"層の書き出し、標準ライブラリ形式と torch 形式の往復、上限での分割、不正な入力の拒否を試験する"}}
import os
import tempfile
import unittest

import shard_write
from shard_manifest import verify_manifest


class WriteLayerShardsTest(unittest.TestCase):
    # {"責務":{"WriteLayerShardsTest":"write_layer_shards と payload の往復、不正入力の拒否を一時ディレクトリで試験する"}}

    # 試験の前に、一時ディレクトリと 3 層の入力を用意する
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = os.path.join(self._tmp.name, "out")
        self.layers = [
            ("embed", {"w": b"e" * 10}),
            ("layer0", {"w": b"l" * 25, "b": b"b" * 5}),
            ("head", {"w": b"h" * 7}),
        ]

    # 試験の後に一時ディレクトリを消す
    def tearDown(self):
        self._tmp.cleanup()

    # 試験名: writes_one_shard_per_layer_in_order
    def test_writes_one_shard_per_layer_in_order(self):
        # 標準ライブラリ形式で書くと、推論の順に 1 層 1 シャードの連番ができ、目次は complete になる
        manifest = shard_write.write_layer_shards(
            self.dir, self.layers, {"arch": "gru"}, "digest-1", use_torch=False)
        names = [s["filename"] for s in manifest["shards"]]
        self.assertEqual(names, ["00001.safetensors", "00002.safetensors", "00003.safetensors"])
        self.assertEqual([s["layer"] for s in manifest["shards"]], ["embed", "layer0", "head"])
        self.assertEqual(manifest["status"], "complete")
        for name in names:
            self.assertTrue(os.path.isfile(os.path.join(self.dir, name)))
        # 書き終えた目次は、保存先と照合しても通る
        verify_manifest(manifest, self.dir)

    # 試験名: splits_large_layer_when_max_bytes_is_given
    def test_splits_large_layer_when_max_bytes_is_given(self):
        # 上限が 10 バイトなら、layer0 の payload は複数の部分に分かれ、番号は連続したままになる
        manifest = shard_write.write_layer_shards(
            self.dir, self.layers, {"arch": "gru"}, "digest-1", max_bytes=10, use_torch=False)
        layer0 = [s for s in manifest["shards"] if s["layer"] == "layer0"]
        self.assertGreater(len(layer0), 1)
        self.assertTrue(all(s["bytes"] <= 10 for s in manifest["shards"]))
        self.assertEqual([s["number"] for s in manifest["shards"]],
                         [str(i).zfill(5) for i in range(1, len(manifest["shards"]) + 1)])
        # 部分のバイト数の合計は、層の payload の大きさと一致する
        total = sum(s["bytes"] for s in layer0)
        self.assertEqual(total, len(shard_write.encode_layer(self.layers[1][1], use_torch=False)))

    # 試験名: stdlib_payload_round_trips_through_decode_layer
    def test_stdlib_payload_round_trips_through_decode_layer(self):
        # 標準ライブラリ形式の payload は、decode_layer で元の値に戻る
        tensors = {"w": b"\x00\x01\x02", "b": b"xyz"}
        payload = shard_write.encode_layer(tensors, use_torch=False)
        self.assertEqual(shard_write.decode_layer(payload), tensors)

    # 試験名: no_partial_files_remain_after_write
    def test_no_partial_files_remain_after_write(self):
        # 書き終えた後の保存先に、一時ファイル（*.partial）が残らない
        shard_write.write_layer_shards(self.dir, self.layers, {"arch": "gru"}, "digest-1", use_torch=False)
        leftovers = [n for n in os.listdir(self.dir) if n.endswith(".partial")]
        self.assertEqual(leftovers, [])

    # 試験名: rejects_invalid_inputs_with_value_error
    def test_rejects_invalid_inputs_with_value_error(self):
        # 層が空、テンソルが dict でない、標準ライブラリ形式で値が bytes でない、架構が dict でない、は ValueError
        with self.assertRaises(ValueError):
            shard_write.write_layer_shards(self.dir, [], {"arch": "gru"}, "d", use_torch=False)
        with self.assertRaises(ValueError):
            shard_write.write_layer_shards(self.dir, [("a", [1, 2])], {"arch": "gru"}, "d", use_torch=False)
        with self.assertRaises(ValueError):
            shard_write.write_layer_shards(self.dir, [("a", {"w": "text"})], {"arch": "gru"}, "d", use_torch=False)
        with self.assertRaises(ValueError):
            shard_write.write_layer_shards(self.dir, self.layers, "gru", "d", use_torch=False)
        # 不正な入力では、保存先に何も作られない
        self.assertFalse(os.path.exists(self.dir))

    # 試験名: rejects_empty_source_digest
    def test_rejects_empty_source_digest(self):
        # 正本のダイジェストが空なら ValueError になり、シャードは書かれない
        with self.assertRaises(ValueError):
            shard_write.write_layer_shards(self.dir, self.layers, {"arch": "gru"}, "", use_torch=False)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "00001.safetensors")))


class TorchPayloadTest(unittest.TestCase):
    # {"責務":{"TorchPayloadTest":"torch が使える時だけ、torch 形式の payload の往復を CPU で試験する"}}

    # 試験名: torch_payload_round_trips_on_cpu
    def test_torch_payload_round_trips_on_cpu(self):
        # torch が無い環境では試験を飛ばす（外部接続や GPU は使わない）
        try:
            import torch
        except ImportError:
            self.skipTest("torch が無いため、torch 形式の試験は飛ばします")
        tensors = {"w": torch.arange(6, dtype=torch.float32).reshape(2, 3)}
        payload = shard_write.encode_layer(tensors, use_torch=True)
        back = shard_write.decode_layer(payload)
        self.assertTrue(torch.equal(back["w"], tensors["w"]))


if __name__ == "__main__":
    unittest.main()
