# board_cut_count（U4802）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"板材の取り数の計算と、拒否する入力を試験する"}}
import unittest

from board_cut_count import board_cut_count


class BoardCutCountTest(unittest.TestCase):
    # {"責務":{"BoardCutCountTest":"board_cut_count の取り数と拒否する入力を試験する"}}

    # 試験名: 刃の幅を含めて長さ方向を割り、切り捨てで取り数を求める
    def test_kerf_is_added_to_each_part_and_floor_applies(self):
        # 100 cm の板から 30 cm の部材を刃の幅 0.5 cm で切る。3 本は 91 cm で収まるが、4 本は 121.5 cm で収まらない
        self.assertEqual(board_cut_count(100, 30, 30, 30, 0.5), 3)

    # 試験名: 刃の幅が 0 なら板の長さを部材の長さで割った商になる
    def test_zero_kerf_gives_plain_division(self):
        # 180 cm の板を 30 cm に切ると 6 本取れる
        self.assertEqual(board_cut_count(180, 90, 30, 90, 0), 6)

    # 試験名: 幅方向も割り、長さ方向と掛け合わせる
    def test_width_direction_multiplies_count(self):
        # 幅 90 cm の板から幅 45 cm の部材は 2 列取れ、長さ方向の 6 本と掛け合わせて 12 本になる
        self.assertEqual(board_cut_count(180, 90, 30, 45, 0), 12)

    # 試験名: 部材が板より大きい時は 0 を返す
    def test_part_larger_than_board_returns_zero(self):
        # 部材の長さが板の長さより大きい
        self.assertEqual(board_cut_count(180, 90, 200, 90, 0), 0)
        # 部材の幅が板の幅より大きい
        self.assertEqual(board_cut_count(180, 90, 30, 100, 0), 0)

    # 試験名: 負の寸法は拒否する
    def test_rejects_negative_dimension(self):
        # 負の板の長さ
        with self.assertRaises(ValueError):
            board_cut_count(-180, 90, 30, 90, 0)
        # 負の刃の幅
        with self.assertRaises(ValueError):
            board_cut_count(180, 90, 30, 90, -0.5)

    # 試験名: 部材の寸法が 0 以下、または数値でない入力は拒否する
    def test_rejects_zero_part_and_non_numeric(self):
        # 部材の長さが 0
        with self.assertRaises(ValueError):
            board_cut_count(180, 90, 0, 90, 0)
        # 文字列は寸法として扱わない
        with self.assertRaises(ValueError):
            board_cut_count("180", 90, 30, 90, 0)


if __name__ == "__main__":
    unittest.main()
