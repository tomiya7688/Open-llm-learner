#!/usr/bin/env python3
# 段階応答の上限（字数・時間）の試験（Z145）。上限内はそのまま返し、超えたら断片を止めて done 行に stopped を付けることを確かめる。
# {"責務":{"ServeGenLimitsTest":"上限内の通過、字数超過での停止と done 行、時間超過での停止、0 以下の拒否、型違いの拒否"},"処理":["偽の時計と断片の一覧で limited_pieces を動かす","停止の時は state と done_doc の結果を確かめる","拒否は ValueError になることを確かめる"],"副作用":{"ファイル":"なし","通信":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_limits  # noqa: E402


class _FakeClock:
    # {"責務":{"_FakeClock":"試験用の時計。呼ばれるたびに step 秒ずつ進む"},"処理":["呼ばれるたびに now を step だけ増やして返す"],"引数":{"step":"一回の呼び出しで進む秒数"},"戻り値":{"now":"現在の秒数"},"副作用":{"プロセス":"なし"}}

    def __init__(self, step=0.0):
        self.now = 0.0
        self.step = step

    def __call__(self):
        # 呼ばれた時点の秒数を返し、次の呼び出しのために進める
        value = self.now
        self.now += self.step
        return value


class ServeGenLimitsTest(unittest.TestCase):
    # {"責務":{"ServeGenLimitsTest":"段階応答の上限（字数・時間）の試験"},"処理":["上限内・超過・拒否の場合を一件ずつ試す"],"引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}

    def test_within_limits_passes_all_pieces(self):
        # 字数も時間も上限内なら、断片は全て返り、done 行に stopped は付かない
        state = {}
        pieces = list(gen_limits.limited_pieces(iter(["ab", "cd", "e"]), 10, 5.0, clock=_FakeClock(0.0), state=state))
        self.assertEqual(pieces, ["ab", "cd", "e"])
        self.assertIsNone(state["stopped"])
        self.assertEqual(gen_limits.done_doc(state), {"done": True})

    def test_char_limit_stops_midway_and_returns_limit_done(self):
        # 累計が上限を超える断片の前で止め、done 行は stopped が limit になる
        state = {}
        pieces = list(gen_limits.limited_pieces(iter(["abcd", "efgh", "ij"]), 6, 5.0, clock=_FakeClock(0.0), state=state))
        self.assertEqual(pieces, ["abcd"])  # 次の "efgh" で 8 字になるので返さない
        self.assertEqual(state["stopped"], "limit")
        self.assertEqual(gen_limits.done_doc(state), {"done": True, "stopped": "limit"})

    def test_time_limit_stops_and_closes_source(self):
        # 時間の上限を超えた時点で止め、元の生成器を閉じる（生成を続けない）
        closed = []

        def source():
            # 断片を出しながら、閉じられた時に記録する
            try:
                for piece in ["a", "b", "c", "d"]:
                    yield piece
            finally:
                closed.append(True)

        state = {}
        clock = _FakeClock(step=1.0)  # 呼ばれるたびに 1 秒進む
        pieces = list(gen_limits.limited_pieces(source(), 100, 2.5, clock=clock, state=state))
        self.assertLess(len(pieces), 4)
        self.assertEqual(state["stopped"], "limit")
        self.assertEqual(gen_limits.done_doc(state), {"done": True, "stopped": "limit"})
        self.assertEqual(closed, [True])

    def test_rejects_zero_or_negative_limits(self):
        # 0 以下の上限（字数・時間）は ValueError で拒否する
        for max_chars, max_seconds in ((0, 1.0), (-3, 1.0), (10, 0), (10, -0.5)):
            with self.subTest(max_chars=max_chars, max_seconds=max_seconds):
                with self.assertRaises(ValueError):
                    gen_limits.limited_pieces(iter(["a"]), max_chars, max_seconds)

    def test_rejects_wrong_types(self):
        # 型違い（文字列・bool・非有限の数）は ValueError で拒否する
        cases = (("10", 1.0), (True, 1.0), (10, "1"), (10, True), (10, float("nan")), (10.5, 1.0))
        for max_chars, max_seconds in cases:
            with self.subTest(max_chars=max_chars, max_seconds=max_seconds):
                with self.assertRaises(ValueError):
                    gen_limits.limited_pieces(iter(["a"]), max_chars, max_seconds)


if __name__ == "__main__":
    unittest.main()
