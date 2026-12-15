# frame_size（U3611）の試験。外寸の式、材料の割り付け、切り損失、不正な入力の拒否を確かめる。
import unittest

from frame_size import frame_size


class FrameSizeTest(unittest.TestCase):
    # {"責務":"外寸を式どおりに求めることを確かめる",
    #  "処理":["作品 300×200、マット 50、見付け 20 で外寸 440×340 になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_outer_size_follows_formula(self):
        r = frame_size(300, 200, 50, 20, 1000)
        self.assertEqual(r["outer_w_mm"], 440)
        self.assertEqual(r["outer_h_mm"], 340)
        self.assertEqual(r["pieces_mm"], [440, 440, 340, 340])

    # {"責務":"刃の幅が 0 のとき、切り損失が 0 で、材料が長さに詰まることを確かめる",
    #  "処理":["長さ 1000 の材料に 440・440・340・340 を詰めると 2 本になることを確かめる","切り損失が 0 であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_zero_kerf_packs_into_two_bars(self):
        r = frame_size(300, 200, 50, 20, 1000)
        self.assertEqual(r["bars"], 2)
        self.assertEqual(r["cuts"], 2)
        self.assertEqual(r["kerf_loss_mm"], 0)
        self.assertEqual(r["bar_layout"], [[440, 440], [340, 340]])

    # {"責務":"刃の幅があると、切断の回数と切り損失が式どおりになることを確かめる",
    #  "処理":["刃の幅 3 で、1 本目は 440+3+440=883、2 本目は 340+3+340=683 になることを確かめる","切り損失が 3 × 2 回 = 6 であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_kerf_adds_loss_per_cut(self):
        r = frame_size(300, 200, 50, 20, 1000, kerf_mm=3)
        self.assertEqual(r["bars"], 2)
        self.assertEqual(r["cuts"], 2)
        self.assertEqual(r["kerf_loss_mm"], 6)

    # {"責務":"材料の長さがちょうど辺の長さのとき、辺ごとに別の材料になることを確かめる",
    #  "処理":["材料の長さ 440 で、440 は 1 本ずつ、340 は 340 + 340 が入らないため 1 本ずつになり、4 本になることを確かめる","切断の回数が 0 であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_bar_equal_to_piece_gives_one_piece_per_bar(self):
        r = frame_size(300, 200, 50, 20, 440)
        self.assertEqual(r["bars"], 4)
        self.assertEqual(r["cuts"], 0)

    # {"責務":"材料の割り付けで、どの材料も材料の長さを超えず、全ての辺が一度ずつ入ることを確かめる",
    #  "処理":["刃の幅を変えた複数の場合で、各材料の使った長さが材料の長さ以下であることを確かめる","全ての辺の合計が割り付けの結果と一致することを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_layout_never_exceeds_bar(self):
        for kerf in (0, 1.5, 3):
            r = frame_size(300, 200, 50, 20, 1000, kerf_mm=kerf)
            placed = sorted(p for b in r["bar_layout"] for p in b)
            self.assertEqual(placed, sorted(r["pieces_mm"]))
            for b in r["bar_layout"]:
                used = sum(b) + kerf * (len(b) - 1)
                self.assertLessEqual(used, 1000 + 1e-9)

    # {"責務":"辺が材料の長さより長い場合に ValueError で拒否することを確かめる",
    #  "処理":["材料の長さ 400 で、外寸の辺 440 を割り付けようとすると ValueError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_piece_longer_than_bar_is_rejected(self):
        with self.assertRaises(ValueError):
            frame_size(300, 200, 50, 20, 400)

    # {"責務":"寸法が 0 以下、または負の場合に ValueError で拒否することを確かめる",
    #  "処理":["作品の幅 0、マット幅 -1、見付け 0、材料の長さ 0 の各場合を拒否することを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_zero_or_negative_dimension_is_rejected(self):
        with self.assertRaises(ValueError):
            frame_size(0, 200, 50, 20, 1000)
        with self.assertRaises(ValueError):
            frame_size(300, 200, -1, 20, 1000)
        with self.assertRaises(ValueError):
            frame_size(300, 200, 50, 0, 1000)
        with self.assertRaises(ValueError):
            frame_size(300, 200, 50, 20, 0)

    # {"責務":"刃の幅が負の場合に ValueError で拒否することを確かめる",
    #  "処理":["刃の幅 -1 が ValueError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_negative_kerf_is_rejected(self):
        with self.assertRaises(ValueError):
            frame_size(300, 200, 50, 20, 1000, kerf_mm=-1)

    # {"責務":"数でない値・bool・有限でない値を拒否することを確かめる",
    #  "処理":["文字列と bool が TypeError になることを確かめる","NaN と無限大が ValueError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_non_number_and_non_finite_are_rejected(self):
        with self.assertRaises(TypeError):
            frame_size("300", 200, 50, 20, 1000)
        with self.assertRaises(TypeError):
            frame_size(True, 200, 50, 20, 1000)
        with self.assertRaises(ValueError):
            frame_size(float("nan"), 200, 50, 20, 1000)
        with self.assertRaises(ValueError):
            frame_size(300, float("inf"), 50, 20, 1000)


if __name__ == "__main__":
    unittest.main()
