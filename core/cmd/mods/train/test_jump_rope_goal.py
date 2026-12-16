# jump_rope_goal（U5216）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"縄跳びの一日ごとの回数の増え方、拒否する入力、表示の形を試験する"}}
import unittest

from jump_rope_goal import jump_rope_goal, jump_rope_goal_text


class JumpRopeGoalTest(unittest.TestCase):
    # {"責務":{"JumpRopeGoalTest":"jump_rope_goal と jump_rope_goal_text の動作を試験する"}}

    # 試験名: 差を日数で等しく増やし、最後が目標の回数になる
    def test_increases_evenly_over_days(self):
        # 100 から 130 まで 3 日なら、毎日 10 ずつ増える
        self.assertEqual(jump_rope_goal(100, 130, 3), [110, 120, 130])
        # 差が 0 なら、毎日同じ回数になる
        self.assertEqual(jump_rope_goal(50, 50, 2), [50, 50])

    # 試験名: 端数は前の日に寄せる
    def test_remainder_goes_to_earlier_days(self):
        # 差 10 を 3 日で割ると 3 余り 1。余りは一日目に寄る
        self.assertEqual(jump_rope_goal(0, 10, 3), [4, 7, 10])
        # 差 7 を 5 日で割ると 1 余り 2。余りは一日目と二日目に寄る
        self.assertEqual(jump_rope_goal(0, 7, 5), [2, 4, 5, 6, 7])

    # 試験名: 日数が 1 の時は目標の回数だけになる
    def test_single_day_returns_goal(self):
        self.assertEqual(jump_rope_goal(20, 45, 1), [45])

    # 試験名: 負の値や範囲外の入力は拒否する
    def test_rejects_negative_or_out_of_range(self):
        with self.assertRaises(ValueError):
            jump_rope_goal(-1, 10, 3)
        with self.assertRaises(ValueError):
            jump_rope_goal(0, -10, 3)
        # 日数が 0 の時は拒否する
        with self.assertRaises(ValueError):
            jump_rope_goal(0, 10, 0)
        # 目標が今の回数より少ない時は拒否する
        with self.assertRaises(ValueError):
            jump_rope_goal(30, 10, 3)

    # 試験名: 整数以外や bool の入力は拒否する
    def test_rejects_non_integer(self):
        with self.assertRaises(ValueError):
            jump_rope_goal(10.5, 20, 3)
        with self.assertRaises(ValueError):
            jump_rope_goal(10, "20", 3)
        with self.assertRaises(ValueError):
            jump_rope_goal(True, 20, 3)

    # 試験名: 結果の単位（回）と表示の形を確かめる
    def test_text_shows_day_and_unit(self):
        # 表示は「N日目 X回」の形で、日の番号は一日目から始まる
        counts = jump_rope_goal(100, 130, 3)
        self.assertEqual(
            jump_rope_goal_text(counts),
            ["1日目 110回", "2日目 120回", "3日目 130回"],
        )


if __name__ == "__main__":
    unittest.main()
