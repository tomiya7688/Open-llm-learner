# neo_offload_schedule の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_offload_schedule import offload_schedule


# {"責務":{"OffloadScheduleTest":"offload_schedule の読み込み・追い出しの順序と、不正・空の入力を確かめる"},
#  "処理":["枠に空きがある間は読み込みだけが出ることを確かめる","枠が埋まったら最も長く使われていない層を追い出してから読み込むことを確かめる","不正な枠数・番号・型と空の使用順が正しく扱われることを確かめる"]}
class OffloadScheduleTest(unittest.TestCase):
    # 正常: 枠に空きがある間は、読み込みだけが出る
    def test_loads_while_slots_are_free(self):
        result = offload_schedule([0, 1], vram_slots=2)
        self.assertEqual(result, [
            {"step": 0, "action": "load", "layer": 0},
            {"step": 1, "action": "load", "layer": 1},
        ])

    # 正常: 枠が埋まれば、最も長く使われていない層を追い出してから読み込む
    def test_evicts_least_recently_used(self):
        result = offload_schedule([0, 1, 2], vram_slots=2)
        self.assertEqual(result, [
            {"step": 0, "action": "load", "layer": 0},
            {"step": 1, "action": "load", "layer": 1},
            {"step": 2, "action": "evict", "layer": 0},
            {"step": 2, "action": "load", "layer": 2},
        ])

    # 正常: 枠にある層を使い直すと、その層は長く使われていない層から外れる
    def test_reuse_refreshes_recency(self):
        result = offload_schedule([0, 1, 0, 2], vram_slots=2)
        self.assertEqual(result, [
            {"step": 0, "action": "load", "layer": 0},
            {"step": 1, "action": "load", "layer": 1},
            {"step": 3, "action": "evict", "layer": 1},
            {"step": 3, "action": "load", "layer": 2},
        ])

    # 正常: 既に枠にある層は、何も出さない
    def test_resident_layer_emits_nothing(self):
        result = offload_schedule([5, 5, 5], vram_slots=1)
        self.assertEqual(result, [{"step": 0, "action": "load", "layer": 5}])

    # 空: 使用順が空なら空の配列
    def test_empty_sequence_gives_empty_list(self):
        self.assertEqual(offload_schedule([], vram_slots=3), [])

    # 不正: 枠の数が 1 未満なら ValueError
    def test_slots_below_one_raise_value_error(self):
        with self.assertRaises(ValueError):
            offload_schedule([0], vram_slots=0)
        with self.assertRaises(ValueError):
            offload_schedule([0], vram_slots=-2)

    # 不正: 層の番号が負なら ValueError
    def test_negative_layer_raises_value_error(self):
        with self.assertRaises(ValueError):
            offload_schedule([0, -1], vram_slots=2)

    # 不正: 使用順が配列でない、枠の数が整数でない、または中身が整数でなければ TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            offload_schedule((0, 1), vram_slots=2)
        with self.assertRaises(TypeError):
            offload_schedule([0], vram_slots=2.0)
        with self.assertRaises(TypeError):
            offload_schedule([True], vram_slots=2)
        with self.assertRaises(TypeError):
            offload_schedule(["0"], vram_slots=2)


if __name__ == "__main__":
    unittest.main()
