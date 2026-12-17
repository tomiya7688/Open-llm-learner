# neo_eviction_log.summarize_evictions の試験。正常・空・不正な入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_eviction_log import summarize_evictions


# {"責務":{"TestSummarizeEvictions":"summarize_evictions の正常・空・不正な入力を確かめる"},
#  "処理":["件数・合計・層の一覧（重複なし・昇順）を確かめる","空のイベント列の結果を確かめる","不正な入力で TypeError と ValueError が出ることを確かめる"]}
class TestSummarizeEvictions(unittest.TestCase):
    # 件数・合計・重複を除いた昇順の層一覧が正しい
    def test_normal_case(self):
        events = [
            {"layer": 3, "bytes": 100},
            {"layer": 1, "bytes": 50},
            {"layer": 3, "bytes": 25},
        ]
        result = summarize_evictions(events)
        self.assertEqual(
            result, {"count": 3, "total_bytes": 175, "layers": [1, 3]}
        )

    # 余分なキーは無視される
    def test_extra_keys_are_ignored(self):
        result = summarize_evictions([{"layer": 0, "bytes": 1, "note": "x"}])
        self.assertEqual(result, {"count": 1, "total_bytes": 1, "layers": [0]})

    # 空のイベント列は件数 0・合計 0・層は空
    def test_empty_list_returns_zeros(self):
        result = summarize_evictions([])
        self.assertEqual(result, {"count": 0, "total_bytes": 0, "layers": []})

    # list でない入力は TypeError
    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_evictions({"layer": 1, "bytes": 1})
        with self.assertRaises(TypeError):
            summarize_evictions(None)

    # イベントが dict でなければ TypeError
    def test_event_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_evictions([(1, 2)])

    # 必須キーが欠けたら ValueError
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_evictions([{"layer": 1}])
        with self.assertRaises(ValueError):
            summarize_evictions([{"bytes": 1}])

    # bytes が負なら ValueError
    def test_negative_bytes_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_evictions([{"layer": 1, "bytes": -1}])

    # layer が負なら ValueError
    def test_negative_layer_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_evictions([{"layer": -1, "bytes": 1}])

    # 値の型が違えば TypeError（bool を含む）
    def test_wrong_value_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            summarize_evictions([{"layer": "1", "bytes": 1}])
        with self.assertRaises(TypeError):
            summarize_evictions([{"layer": 1, "bytes": 1.5}])
        with self.assertRaises(TypeError):
            summarize_evictions([{"layer": True, "bytes": 1}])


if __name__ == "__main__":
    unittest.main()
