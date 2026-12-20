"""checkpoint_keep_policy モジュールの単体試験。"""

import unittest

from checkpoint_keep_policy import plan_checkpoint_keep


# CheckpointKeepPolicyTest
# {
#   "責務": "保持方針の並び順、件数上限、容量上限、不正値の扱いを検査する。",
#   "処理": "各テストが plan_checkpoint_keep を直接呼び、戻り値の keep と delete を照合する。",
#   "引数": "なし（unittest が渡す self のみ）。",
#   "戻り値": "なし。",
#   "副作用": "なし。",
#   "エラー": "期待と異なる結果や例外は unittest の失敗として報告される。",
#   "補足": "連番名の数値比較と、非連番名の辞書順比較の両方を確かめる。"
# }
class CheckpointKeepPolicyTest(unittest.TestCase):
    # 連番名は数字の大きさで新しさを決める（辞書順だと step10 が step9 より古くなるため）。
    def test_step_numbers_compare_as_integers(self):
        sizes = {"checkpoint-step9.pt": 1, "checkpoint-step10.pt": 1, "checkpoint-step100.pt": 1}
        result = plan_checkpoint_keep(sizes, max_count=2, max_bytes=100)
        self.assertEqual(result["keep"], ["checkpoint-step100.pt", "checkpoint-step10.pt"])
        self.assertEqual(result["delete"], ["checkpoint-step9.pt"])

    # 件数上限で先頭から残し、残りを消す対象にする。
    def test_max_count_limits_kept_files(self):
        sizes = {"checkpoint-step1.pt": 5, "checkpoint-step2.pt": 5, "checkpoint-step3.pt": 5}
        result = plan_checkpoint_keep(sizes, max_count=1, max_bytes=1000)
        self.assertEqual(result["keep"], ["checkpoint-step3.pt"])
        self.assertEqual(result["delete"], ["checkpoint-step2.pt", "checkpoint-step1.pt"])

    # 合計容量の上限に達した地点で残すのを止める。
    def test_max_bytes_limits_total_size(self):
        sizes = {"checkpoint-step1.pt": 40, "checkpoint-step2.pt": 40, "checkpoint-step3.pt": 40}
        result = plan_checkpoint_keep(sizes, max_count=10, max_bytes=80)
        self.assertEqual(result["keep"], ["checkpoint-step3.pt", "checkpoint-step2.pt"])
        self.assertEqual(result["delete"], ["checkpoint-step1.pt"])

    # 先頭より後ろに小さいファイルがあっても、先頭から連続した範囲だけを残す。
    def test_keep_is_contiguous_prefix_even_if_later_file_fits(self):
        sizes = {"checkpoint-step1.pt": 1, "checkpoint-step2.pt": 50, "checkpoint-step3.pt": 60}
        result = plan_checkpoint_keep(sizes, max_count=10, max_bytes=100)
        # 新しい順は step3(60), step2(50), step1(1)。step3 で 60 残り、step2 は 110 で超えるため止まる。
        self.assertEqual(result["keep"], ["checkpoint-step3.pt"])
        self.assertEqual(result["delete"], ["checkpoint-step2.pt", "checkpoint-step1.pt"])

    # 連番名と非連番名が混ざる場合も、連番名を新しい側として扱い、全体が決定的になる。
    def test_mixed_names_put_step_names_first(self):
        sizes = {"best.pt": 1, "checkpoint-step2.pt": 1, "zzz.pt": 1}
        result = plan_checkpoint_keep(sizes, max_count=10, max_bytes=100)
        self.assertEqual(result["keep"], ["checkpoint-step2.pt", "zzz.pt", "best.pt"])
        self.assertEqual(result["delete"], [])

    # 非連番名は辞書順の降順で並ぶ。
    def test_non_step_names_use_lexicographic_descending(self):
        sizes = {"a.pt": 1, "c.pt": 1, "b.pt": 1}
        result = plan_checkpoint_keep(sizes, max_count=2, max_bytes=100)
        self.assertEqual(result["keep"], ["c.pt", "b.pt"])
        self.assertEqual(result["delete"], ["a.pt"])

    # 上限が 0 なら何も残さず、全件を消す対象にする。
    def test_zero_limits_keep_nothing(self):
        sizes = {"checkpoint-step1.pt": 0, "checkpoint-step2.pt": 3}
        result = plan_checkpoint_keep(sizes, max_count=0, max_bytes=100)
        self.assertEqual(result["keep"], [])
        self.assertEqual(result["delete"], ["checkpoint-step2.pt", "checkpoint-step1.pt"])

    # 空の入力では両方とも空の一覧になる。
    def test_empty_input(self):
        self.assertEqual(plan_checkpoint_keep({}, max_count=3, max_bytes=3), {"keep": [], "delete": []})

    # サイズ 0 のファイルは容量を使わないので、件数上限の内で残る。
    def test_zero_size_file_is_kept_within_count(self):
        sizes = {"checkpoint-step1.pt": 0, "checkpoint-step2.pt": 0}
        result = plan_checkpoint_keep(sizes, max_count=2, max_bytes=0)
        self.assertEqual(result["keep"], ["checkpoint-step2.pt", "checkpoint-step1.pt"])
        self.assertEqual(result["delete"], [])

    # 上限が負数なら ValueError。
    def test_negative_limits_raise(self):
        with self.assertRaises(ValueError):
            plan_checkpoint_keep({"checkpoint-step1.pt": 1}, max_count=-1, max_bytes=10)
        with self.assertRaises(ValueError):
            plan_checkpoint_keep({"checkpoint-step1.pt": 1}, max_count=1, max_bytes=-1)

    # サイズが負数なら ValueError。
    def test_negative_size_raises(self):
        with self.assertRaises(ValueError):
            plan_checkpoint_keep({"checkpoint-step1.pt": -1}, max_count=1, max_bytes=10)

    # 整数でない上限・サイズ（bool を含む）は ValueError。
    def test_non_int_values_raise(self):
        with self.assertRaises(ValueError):
            plan_checkpoint_keep({"checkpoint-step1.pt": 1}, max_count=True, max_bytes=10)
        with self.assertRaises(ValueError):
            plan_checkpoint_keep({"checkpoint-step1.pt": 1.5}, max_count=1, max_bytes=10)


if __name__ == "__main__":
    unittest.main()
