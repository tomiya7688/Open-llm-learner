# V4129 単位換算系（歩留まり・練習の距離・額の外寸）の 0 と負の数の試験。外部通信はしない。
import unittest

import frame_size as fs
import sport_pace as sp
import yield_rate as yr


# {"責務":{"UnitsBoundaryTest":"歩留まり・練習の距離・額の外寸の関数が 0 と負の数を正しく扱うことを確かめる"}}
class UnitsBoundaryTest(unittest.TestCase):
    # {"責務":{"test_yield_zero_output_allowed":"産出量 0 は有効（歩留まり 0.0％）で、投入量 0 は拒否されることを確かめる"},
    #  "処理":["投入 10・産出 0 で歩留まり 0.0 を確かめ、投入 0 を ValueError で拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_yield_zero_output_allowed(self):
        got = yr.yield_summary([[10, 0]])
        self.assertEqual(got["yield_percent"], 0.0)
        self.assertEqual(got["total_output"], 0)
        with self.assertRaises(ValueError):
            yr.yield_summary([[0, 5]])

    # {"責務":{"test_yield_negative_rejected":"負の産出量・負の投入量を ValueError で拒否し、空の入力も拒否することを確かめる"},
    #  "処理":["産出 -1、投入 -10、空の list を拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_yield_negative_rejected(self):
        with self.assertRaises(ValueError):
            yr.yield_summary([[10, -1]])
        with self.assertRaises(ValueError):
            yr.yield_summary([[-10, 5]])
        with self.assertRaises(ValueError):
            yr.yield_summary([])

    # {"責務":{"test_practice_zero_or_negative_rejected":"練習の時間と距離の 0 や負の数を ValueError で拒否することを確かめる"},
    #  "処理":["時間 0・時間 -5・距離 0・距離 -100 の行をそれぞれ拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_practice_zero_or_negative_rejected(self):
        bad_rows = [
            {"date": "2026-05-04", "event": "自由形", "minutes": 0, "meters": 100},
            {"date": "2026-05-04", "event": "自由形", "minutes": -5, "meters": 100},
            {"date": "2026-05-04", "event": "自由形", "minutes": 10, "meters": 0},
            {"date": "2026-05-04", "event": "自由形", "minutes": 10, "meters": -100},
        ]
        for row in bad_rows:
            with self.subTest(row=row):
                with self.assertRaises(ValueError):
                    sp.summarize_practice([row])

    # {"責務":{"test_practice_no_distance_has_no_pace":"距離のない行だけの種目は時間を数え、ペースは None になることを確かめる"},
    #  "処理":["距離を省いた 30 分の行で、minutes が 30、ペースが None になることを確かめる"],"引数":{},"戻り値":[]}
    def test_practice_no_distance_has_no_pace(self):
        got = sp.summarize_practice([{"date": "2026-05-04", "event": "体幹", "minutes": 30}])
        self.assertEqual(got["by_event"]["体幹"]["minutes"], 30)
        self.assertIsNone(got["by_event"]["体幹"]["pace_min_per_100m"])

    # {"責務":{"test_frame_zero_or_negative_rejected":"作品・マット・見付けの 0 と負の寸法、負の刃の幅を ValueError で拒否することを確かめる"},
    #  "処理":["作品の幅 0、高さ -1、マット幅 0、見付け -2、材料の長さ 0、刃の幅 -0.5 を拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_frame_zero_or_negative_rejected(self):
        cases = [
            dict(work_w_mm=0, work_h_mm=400, mat_mm=20, face_mm=10, bar_mm=2000),
            dict(work_w_mm=300, work_h_mm=-1, mat_mm=20, face_mm=10, bar_mm=2000),
            dict(work_w_mm=300, work_h_mm=400, mat_mm=0, face_mm=10, bar_mm=2000),
            dict(work_w_mm=300, work_h_mm=400, mat_mm=20, face_mm=-2, bar_mm=2000),
            dict(work_w_mm=300, work_h_mm=400, mat_mm=20, face_mm=10, bar_mm=0),
            dict(work_w_mm=300, work_h_mm=400, mat_mm=20, face_mm=10, bar_mm=2000, kerf_mm=-0.5),
        ]
        for kwargs in cases:
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    fs.frame_size(**kwargs)

    # {"責務":{"test_frame_zero_kerf_and_outer_size":"刃の幅 0 は有効で、外寸は作品＋両側のマット幅と見付けの幅になることを確かめる"},
    #  "処理":["300×400・マット 20・見付け 10・材料 2000 で外寸 360×460、材料 1 本、切り損失 0 を確かめる"],"引数":{},"戻り値":[]}
    def test_frame_zero_kerf_and_outer_size(self):
        got = fs.frame_size(300, 400, 20, 10, 2000, kerf_mm=0)
        self.assertEqual(got["outer_w_mm"], 360)
        self.assertEqual(got["outer_h_mm"], 460)
        self.assertEqual(got["bars"], 1)
        self.assertEqual(got["kerf_loss_mm"], 0)

    # {"責務":{"test_frame_bar_shorter_than_side_rejected":"材料の長さより長い辺がある時は割り付けせず ValueError になることを確かめる"},
    #  "処理":["外寸の高さ 460 に対し材料 400 で ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_frame_bar_shorter_than_side_rejected(self):
        with self.assertRaises(ValueError):
            fs.frame_size(300, 400, 20, 10, 400)


if __name__ == "__main__":
    unittest.main()
