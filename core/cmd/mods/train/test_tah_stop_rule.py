# tah_stop_rule の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"停止の判定、終了記号と最大長の優先順位、不正な入力の拒否を試験する"}}
import unittest

from tah_stop_rule import should_stop


class ShouldStopTest(unittest.TestCase):
    # {"責務":{"ShouldStopTest":"should_stop の判定と拒否する入力を試験する"}}

    # 終了の ID を生成したら、終了記号で止める
    def test_stops_on_end_token(self):
        result = should_stop([5, 7], 10, {7}, 7)
        self.assertEqual(result, {"stop": True, "reason": "終了記号"})

    # 生成数が最大長に達したら、最大長で止める（境界: ちょうど最大長）
    def test_stops_at_max_length_exactly(self):
        result = should_stop([1, 2, 3], 3, {99}, 3)
        self.assertEqual(result, {"stop": True, "reason": "最大長"})

    # 最大長の一つ手前は続ける（境界）
    def test_continues_one_before_max(self):
        result = should_stop([1, 2], 3, {99}, 2)
        self.assertEqual(result, {"stop": False, "reason": "継続"})

    # 終了記号と最大長が同時なら、終了記号の理由を返す（優先順位）
    def test_end_token_wins_over_max_length(self):
        result = should_stop([1, 2, 3], 3, {3}, 3)
        self.assertEqual(result["reason"], "終了記号")
        self.assertTrue(result["stop"])

    # 終了の集合が空、または直前の ID が None の時は終了記号では止めない
    def test_empty_end_set_and_none_last_token(self):
        self.assertEqual(should_stop([], 5, set(), None), {"stop": False, "reason": "継続"})
        self.assertEqual(should_stop([1], 5, frozenset(), 1), {"stop": False, "reason": "継続"})

    # 型が違う入力、最大長が 1 未満、ID が負の時は拒否する
    def test_rejects_bad_inputs(self):
        with self.assertRaises(TypeError):
            should_stop((1,), 3.0, set(), None)
        with self.assertRaises(TypeError):
            should_stop((1,), 3, [2], None)
        with self.assertRaises(TypeError):
            should_stop((True,), 3, set(), None)
        with self.assertRaises(ValueError):
            should_stop((1,), 0, set(), None)
        with self.assertRaises(ValueError):
            should_stop((-1,), 3, set(), None)


if __name__ == "__main__":
    unittest.main()
