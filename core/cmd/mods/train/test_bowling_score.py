# bowling_score（U5020）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ボウリングの累計スコアの計算と、拒否する投球を試験する"}}
import unittest

from bowling_score import bowling_score


class BowlingScoreTest(unittest.TestCase):
    # {"責務":{"BowlingScoreTest":"bowling_score の累計スコア、十フレーム目、拒否する投球を試験する"}}

    # 試験名: ストライクとスペアの加点を次の投球から足す（代表的な一試合）
    def test_typical_game_with_strike_and_spare(self):
        # 一〜十フレームの投球。確定した累計は 20, 39, 48, 66, 74, 84, 90, 120, 148, 167
        rolls = [10, 7, 3, 9, 0, 10, 0, 8, 8, 2, 0, 6, 10, 10, 10, 8, 1]
        result = bowling_score(rolls)
        self.assertEqual(result["cumulative"], [20, 39, 48, 66, 74, 84, 90, 120, 148, 167])

    # 試験名: 全てストライクの完全試合は 300 点になる
    def test_perfect_game_is_300(self):
        result = bowling_score([10] * 12)
        self.assertEqual(result["cumulative"][-1], 300)
        self.assertEqual(len(result["cumulative"]), 10)

    # 試験名: ガターだけなら全フレームの累計は 0 のまま
    def test_gutter_game_is_zero(self):
        result = bowling_score([0] * 20)
        self.assertEqual(result["cumulative"], [0] * 10)

    # 試験名: 九ピンずつの投球は、フレームごとに 9 点ずつ累計が増える
    def test_nine_and_miss_adds_nine_per_frame(self):
        result = bowling_score([9, 0] * 10)
        self.assertEqual(result["cumulative"], [9, 18, 27, 36, 45, 54, 63, 72, 81, 90])

    # 試験名: 十フレーム目は別に採点し、スペアは埋め球の一投を、ストライクは二投を加える
    def test_tenth_frame_uses_fill_balls(self):
        # 九フレームまでガター。十フレーム目がスペアなら 10 + 5 = 15 点
        self.assertEqual(bowling_score([0] * 18 + [7, 3, 5])["cumulative"][-1], 15)
        # 十フレーム目がストライクで埋め球が 10, 10 なら 30 点
        self.assertEqual(bowling_score([0] * 18 + [10, 10, 10])["cumulative"][-1], 30)

    # 試験名: 得点が確定しないフレームは含めない
    def test_incomplete_frames_are_excluded(self):
        # 最初のストライクは次の二投が無いため確定しない
        self.assertEqual(bowling_score([10])["cumulative"], [])
        # ストライクは次の二投（3 と 4）が揃うまで確定しない。揃えば 17 点、続く二投目も確定する
        self.assertEqual(bowling_score([10, 3])["cumulative"], [])
        self.assertEqual(bowling_score([10, 3, 4])["cumulative"], [17, 24])
        # 最後のスペアは埋め球が無いため確定しない
        self.assertEqual(bowling_score([5, 5, 3, 4, 6, 4])["cumulative"], [13, 20])

    # 試験名: 結果の単位（点）と表示の文の形を確かめる
    def test_unit_and_text_form(self):
        result = bowling_score([0] * 20)
        self.assertEqual(result["unit"], "点")
        self.assertEqual(result["text"], "フレーム別の累計: 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 点")

    # 試験名: ピン数が範囲外、整数でない、bool の投球は拒否する
    def test_rejects_invalid_pins(self):
        # 10 を超えるピン数
        with self.assertRaises(ValueError):
            bowling_score([11])
        # 負のピン数
        with self.assertRaises(ValueError):
            bowling_score([-1])
        # 小数は整数として扱わない
        with self.assertRaises(ValueError):
            bowling_score([2.0])
        # bool は整数として扱わない
        with self.assertRaises(ValueError):
            bowling_score([True])

    # 試験名: 一フレームの二投の合計が 10 を超える時は拒否する
    def test_rejects_frame_total_over_ten(self):
        with self.assertRaises(ValueError):
            bowling_score([6, 5])

    # 試験名: 十フレーム目の組み合わせが規則に合わない時、または十フレーム後に投球が残る時は拒否する
    def test_rejects_invalid_tenth_frame_and_extra_rolls(self):
        # 十フレームが二投のみの合計で、三投目を受け取れない形（三投目が残る）
        with self.assertRaises(ValueError):
            bowling_score([0] * 18 + [3, 4, 1])
        # ストライクの後の埋め球の合計が 10 を超える（二投目 10 未満）
        with self.assertRaises(ValueError):
            bowling_score([0] * 18 + [10, 3, 8])
        # 十フレームの後に余分な投球がある
        with self.assertRaises(ValueError):
            bowling_score([0] * 20 + [1])

    # 試験名: リスト・タプル以外の入力は拒否する
    def test_rejects_non_sequence(self):
        with self.assertRaises(ValueError):
            bowling_score("10")


if __name__ == "__main__":
    unittest.main()
