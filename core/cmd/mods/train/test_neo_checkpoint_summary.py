# neo_checkpoint_summary の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_checkpoint_summary import summarize_keep

# 試験用のチェックポイント一覧（step 1〜4、容量はそれぞれ 10・20・30・40）
_CHECKPOINTS = [
    {"step": 1, "bytes": 10},
    {"step": 2, "bytes": 20},
    {"step": 3, "bytes": 30},
    {"step": 4, "bytes": 40},
]


# {"責務":{"SummarizeKeepTest":"summarize_keep の件数と容量の集計、不正・空の入力を確かめる"},
#  "処理":["残す・捨てるの集計が正しいことを確かめる","空の入力が全て 0 になることを確かめる","不正な型・欠けた鍵・未知の step・重なりを確かめる"]}
class SummarizeKeepTest(unittest.TestCase):
    # 正常: keep と drop の件数と容量を集計する
    def test_counts_and_bytes(self):
        result = summarize_keep({"keep": [3, 4], "drop": [1, 2]}, _CHECKPOINTS)
        self.assertEqual(result, {"kept_count": 2, "dropped_count": 2, "kept_bytes": 70, "dropped_bytes": 30})

    # 正常: 全部残すと捨てる側は 0
    def test_all_kept(self):
        result = summarize_keep({"keep": [1, 2, 3, 4], "drop": []}, _CHECKPOINTS)
        self.assertEqual(result["kept_bytes"], 100)
        self.assertEqual(result["dropped_count"], 0)

    # 正常: checkpoints にあって keep にも drop にも無い step は無視する
    def test_step_missing_from_both_lists_is_ignored(self):
        result = summarize_keep({"keep": [4], "drop": []}, _CHECKPOINTS)
        self.assertEqual(result, {"kept_count": 1, "dropped_count": 0, "kept_bytes": 40, "dropped_bytes": 0})

    # 空: 全て空なら件数と容量は全て 0
    def test_empty_inputs_give_zeros(self):
        result = summarize_keep({"keep": [], "drop": []}, [])
        self.assertEqual(result, {"kept_count": 0, "dropped_count": 0, "kept_bytes": 0, "dropped_bytes": 0})

    # 不正: result が辞書でなければ TypeError
    def test_non_dict_result_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_keep([1, 2], _CHECKPOINTS)

    # 不正: keep か drop の鍵が無ければ ValueError
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_keep({"keep": [1]}, _CHECKPOINTS)

    # 不正: keep がリストでなければ TypeError
    def test_non_list_keep_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_keep({"keep": 1, "drop": []}, _CHECKPOINTS)

    # 不正: step が整数でなければ TypeError（bool を含む）
    def test_bool_step_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_keep({"keep": [True], "drop": []}, _CHECKPOINTS)

    # 不正: checkpoints に無い step は ValueError
    def test_unknown_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_keep({"keep": [9], "drop": []}, _CHECKPOINTS)

    # 不正: keep と drop に同じ step があれば ValueError
    def test_overlap_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_keep({"keep": [1], "drop": [1]}, _CHECKPOINTS)

    # 不正: 同じリスト内で step が重複すれば ValueError
    def test_duplicate_in_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_keep({"keep": [1, 1], "drop": []}, _CHECKPOINTS)

    # 不正: checkpoints の step が重複すれば ValueError
    def test_duplicate_checkpoint_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_keep({"keep": [], "drop": []}, [{"step": 1, "bytes": 1}, {"step": 1, "bytes": 2}])

    # 不正: checkpoints の項目に bytes が無ければ ValueError
    def test_missing_bytes_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_keep({"keep": [], "drop": []}, [{"step": 1}])


if __name__ == "__main__":
    unittest.main()
