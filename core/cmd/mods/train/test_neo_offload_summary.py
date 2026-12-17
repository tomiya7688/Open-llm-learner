# neo_offload_summary の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_offload_schedule import offload_schedule
from neo_offload_summary import summarize_offload


# {"責務":{"OffloadSummaryTest":"summarize_offload の集計、使用割合の式、空・不正な予定の扱いを確かめる"},
#  "処理":["実際の予定から読み込み・追い出し・使用回数と割合が出ることを確かめる","枠が埋まらない時は割合 1.0 になることを確かめる","空の予定と不正な予定の例外を確かめる"]}
class OffloadSummaryTest(unittest.TestCase):
    # 正常: 追い出しが起きる予定は、読み込み・追い出し・使用回数と割合（4 ÷ 6）が出る
    def test_summary_with_evictions(self):
        schedule = offload_schedule([0, 1, 2, 0], 2)
        result = summarize_offload(schedule, 2)
        self.assertEqual(result, {"loads": 4, "evicts": 2, "steps": 4, "vram_use_ratio": 0.6667})

    # 正常: 読み込みが枠の数に届かない時は割合 1.0
    def test_ratio_is_one_when_slots_never_fill(self):
        schedule = offload_schedule([0, 1], 3)
        result = summarize_offload(schedule, 3)
        self.assertEqual(result, {"loads": 2, "evicts": 0, "steps": 2, "vram_use_ratio": 1.0})

    # 空: 予定が空なら全て 0 と割合 0.0
    def test_empty_schedule(self):
        result = summarize_offload([], 2)
        self.assertEqual(result, {"loads": 0, "evicts": 0, "steps": 0, "vram_use_ratio": 0.0})

    # 不正: schedule が配列でなければ TypeError
    def test_non_list_schedule_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_offload("load", 2)

    # 不正: 要素が辞書でなければ TypeError
    def test_non_dict_item_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_offload([("load", 0)], 2)

    # 不正: 要素の鍵が欠けていれば ValueError
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_offload([{"step": 0, "action": "load"}], 2)

    # 不正: action が load・evict 以外なら ValueError
    def test_unknown_action_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_offload([{"step": 0, "action": "swap", "layer": 1}], 2)

    # 不正: vram_slots が 0 なら ValueError、文字列なら TypeError
    def test_vram_slots_checks(self):
        with self.assertRaises(ValueError):
            summarize_offload([], 0)
        with self.assertRaises(TypeError):
            summarize_offload([], "2")

    # 不正: vram_slots が bool なら TypeError
    def test_bool_vram_slots_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_offload([], True)


if __name__ == "__main__":
    unittest.main()
