import unittest

from neo_shard_name_text import shard_name_text


class ShardNameTextTest(unittest.TestCase):
    # 正常系: 5 桁ゼロ埋めと 2 種類の拡張子を確認する

    def test_builds_safetensors_name(self):
        self.assertEqual(shard_name_text(3, "safetensors"), "layer-00003.safetensors")

    def test_builds_bin_name(self):
        self.assertEqual(shard_name_text(12, "bin"), "layer-00012.bin")

    # 境界値: 番号の最小と最大を確認する

    def test_accepts_lower_bound(self):
        self.assertEqual(shard_name_text(0, "bin"), "layer-00000.bin")

    def test_accepts_upper_bound(self):
        self.assertEqual(shard_name_text(99999, "safetensors"), "layer-99999.safetensors")

    # 拒否系: 範囲外の番号と不正な拡張子を確認する

    def test_rejects_out_of_range_index(self):
        with self.assertRaises(ValueError):
            shard_name_text(-1, "bin")
        with self.assertRaises(ValueError):
            shard_name_text(100000, "bin")

    def test_rejects_unknown_extension(self):
        for ext in ["txt", "", "BIN", " bin", "safetensors.bin"]:
            with self.assertRaises(ValueError):
                shard_name_text(1, ext)

    def test_rejects_bool_index(self):
        with self.assertRaises(TypeError):
            shard_name_text(True, "bin")

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            shard_name_text(3.0, "bin")
        with self.assertRaises(TypeError):
            shard_name_text(3, None)


if __name__ == "__main__":
    unittest.main()
