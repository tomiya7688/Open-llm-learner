# practice_remaining（U5320）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"残り時間と達成率の計算、上限・下限の扱い、範囲外の拒否、結果の表示を試験する"}}
import unittest

from practice_remaining import practice_remaining


class PracticeRemainingTest(unittest.TestCase):
    # {"責務":{"PracticeRemainingTest":"practice_remaining の計算結果と拒否する入力を試験する"}}

    # 試験名: 代表的な値で残りと達成率を求める
    def test_typical_values(self):
        # 目標 60 分・練習 30 分 → 残り 30 分、達成率 50.0
        result = practice_remaining(60, 30)
        self.assertEqual(result["残り分"], 30)
        self.assertEqual(result["達成率"], 50.0)
        # 目標 3 分・練習 1 分 → 33.333… → 33.3（四捨五入）
        self.assertEqual(practice_remaining(3, 1)["達成率"], 33.3)

    # 試験名: 練習が目標を超えた時は残り 0、達成率は上限 100
    def test_exceeding_target_is_clamped(self):
        result = practice_remaining(30, 45)
        self.assertEqual(result["残り分"], 0)
        self.assertEqual(result["達成率"], 100.0)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            practice_remaining(0, 0)      # 目標は 1 以上
        with self.assertRaises(ValueError):
            practice_remaining(1441, 0)   # 目標の上限超え
        with self.assertRaises(ValueError):
            practice_remaining(60, -1)    # 練習は負にできない
        with self.assertRaises(ValueError):
            practice_remaining(60.5, 0)   # 整数でない
        with self.assertRaises(ValueError):
            practice_remaining(60, True)  # 真偽値は拒否

    # 試験名: 結果は整数の残り・数値の達成率、表示は「分」「%」を含む
    def test_result_type_and_display(self):
        result = practice_remaining(60, 30)
        self.assertIsInstance(result["残り分"], int)
        self.assertIsInstance(result["達成率"], float)
        self.assertEqual(result["表示"], "残り 30 分、達成率 50.0%")


if __name__ == "__main__":
    unittest.main()
