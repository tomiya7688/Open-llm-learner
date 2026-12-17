# neo_resume_pipeline の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_resume_pipeline import decide_resume

SAVED = "tier=gpu_low;layers=MMMW"
SAME = "tier=gpu_low;layers=MMMW"
CHECKPOINTS = [
    {"step": 100, "bytes": 10},
    {"step": 200, "bytes": 10},
    {"step": 300, "bytes": 10},
]


# {"責務":{"DecideResumeTest":"decide_resume の再開判定、再開地点、保持の結果、不正・空の入力を確かめる"},
#  "処理":["署名が一致する時、再開地点と保持・捨てる分が出ることを確かめる","署名が違う時、再開せず理由が出ることを確かめる","空のチェックポイントと、範囲外の再開 step を確かめる","不正な型と値が例外になることを確かめる"]}
class DecideResumeTest(unittest.TestCase):
    # 正常: 署名が一致し、件数の上限で 200 と 300 を残し、250 以下で最大の 200 から再開する
    def test_matching_signature_gives_resume_point(self):
        result = decide_resume(SAVED, SAME, CHECKPOINTS, 250, 2, 100)
        self.assertEqual(
            result,
            {"ok": True, "reason": "再開できます", "step": 200, "keep": [200, 300], "drop": [100]},
        )

    # 問題: 署名が違えば再開できず、違うキーが理由に入り、保持の結果は空
    def test_different_signature_blocks_resume(self):
        result = decide_resume(SAVED, "tier=cpu_only;layers=MMMW", CHECKPOINTS, 250, 2, 100)
        self.assertFalse(result["ok"])
        self.assertIn("tier", result["reason"])
        self.assertIsNone(result["step"])
        self.assertEqual(result["keep"], [])
        self.assertEqual(result["drop"], [])

    # 正常: 再開したい step より小さいチェックポイントが無ければ、step は None
    def test_wanted_step_before_all_gives_none(self):
        result = decide_resume(SAVED, SAME, CHECKPOINTS, 50, 5, 100)
        self.assertTrue(result["ok"])
        self.assertIsNone(result["step"])

    # 空: チェックポイントが空でも、署名が一致していれば ok は True で step は None
    def test_empty_checkpoints_gives_no_step(self):
        result = decide_resume(SAVED, SAME, [], 10, 5, 100)
        self.assertTrue(result["ok"])
        self.assertIsNone(result["step"])
        self.assertEqual(result["keep"], [])
        self.assertEqual(result["drop"], [])

    # 境界: step 0 は再開地点の候補にしないので、0 しか残らない時は step が None（例外にはならない）
    def test_step_zero_is_not_a_resume_candidate(self):
        result = decide_resume(SAVED, SAME, [{"step": 0, "bytes": 1}, {"step": 5, "bytes": 1}], 3, 5, 10)
        self.assertTrue(result["ok"])
        self.assertEqual(result["keep"], [0, 5])
        self.assertIsNone(result["step"])

    # 不正: 署名が空の文字列なら ValueError
    def test_empty_signature_raises_value_error(self):
        with self.assertRaises(ValueError):
            decide_resume("", SAME, CHECKPOINTS, 250, 2, 100)

    # 不正: 署名が文字列でなければ TypeError
    def test_signature_not_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            decide_resume(SAVED, 1, CHECKPOINTS, 250, 2, 100)

    # 不正: 署名が違っていても、チェックポイントの不正は ValueError
    def test_bad_checkpoint_raises_even_when_signature_differs(self):
        with self.assertRaises(ValueError):
            decide_resume(SAVED, "tier=cpu_only;layers=MMMW", [{"step": 1}], 250, 2, 100)

    # 不正: 再開したい step が負なら ValueError
    def test_negative_wanted_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            decide_resume(SAVED, SAME, CHECKPOINTS, -1, 2, 100)

    # 不正: チェックポイントが配列でなければ TypeError
    def test_checkpoints_not_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            decide_resume(SAVED, SAME, {"step": 100}, 250, 2, 100)

    # 不正: 残す最大件数が 0 なら ValueError
    def test_zero_max_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            decide_resume(SAVED, SAME, CHECKPOINTS, 250, 0, 100)

    # 不正: step が重複していれば ValueError
    def test_duplicate_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            decide_resume(SAVED, SAME, [{"step": 1, "bytes": 1}, {"step": 1, "bytes": 1}], 1, 2, 10)


if __name__ == "__main__":
    unittest.main()
