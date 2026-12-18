import unittest

from neo_memory_offload_label import neo_memory_offload_label


class NeoMemoryOffloadLabelTest(unittest.TestCase):
    # 正常系: 3 種の扱いが日本語の表示名になることを確認する

    def test_maps_three_modes_to_labels(self):
        self.assertEqual(neo_memory_offload_label("keep"), "常駐")
        self.assertEqual(neo_memory_offload_label("offload"), "退避")
        self.assertEqual(neo_memory_offload_label("drop"), "破棄")

    # 拒否系: 未対応の値と型違いを確認する

    def test_unknown_mode_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_memory_offload_label("delete")
        with self.assertRaises(ValueError):
            neo_memory_offload_label("KEEP")
        with self.assertRaises(ValueError):
            neo_memory_offload_label("")

    def test_non_string_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_memory_offload_label(None)
        with self.assertRaises(TypeError):
            neo_memory_offload_label(True)
        with self.assertRaises(TypeError):
            neo_memory_offload_label(1)


if __name__ == "__main__":
    unittest.main()
