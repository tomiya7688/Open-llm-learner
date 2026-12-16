# carpet_piece_count（U5017）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"カーペットの枚数と継ぎ目の計算と、拒否する入力を試験する"}}
import unittest

from carpet_piece_count import carpet_piece_count


class CarpetPieceCountTest(unittest.TestCase):
    # {"責務":{"CarpetPieceCountTest":"carpet_piece_count の枚数と継ぎ目、拒否する入力を試験する"}}

    # 試験名: 幅の方向に並べる枚数を切り上げ、継ぎ目は枚数から一を引く
    def test_pieces_round_up_and_seams_are_one_less(self):
        # 部屋の横 500 cm を幅 182 cm で割ると 2.74 なので、切り上げて 3 枚、継ぎ目は 2 か所
        result = carpet_piece_count(400, 500, 182)
        self.assertEqual(result["pieces"], 3)
        self.assertEqual(result["seams"], 2)

    # 試験名: 部屋の横がカーペットの幅以下なら一枚で足り、継ぎ目は 0 になる
    def test_single_piece_has_no_seam(self):
        # 横 180 cm の部屋に幅 200 cm のカーペットは一枚で足りる
        result = carpet_piece_count(300, 180, 200)
        self.assertEqual(result["pieces"], 1)
        self.assertEqual(result["seams"], 0)

    # 試験名: 割り切れる場合は切り上げの余りを加えない
    def test_exact_division_adds_no_extra_piece(self):
        # 横 364 cm は幅 182 cm でちょうど 2 枚
        result = carpet_piece_count(400, 364, 182)
        self.assertEqual(result["pieces"], 2)
        self.assertEqual(result["seams"], 1)

    # 試験名: 結果の単位（枚）と表示の文の形を確かめる
    def test_unit_and_text_form(self):
        result = carpet_piece_count(400, 500, 182)
        self.assertEqual(result["unit"], "枚")
        self.assertEqual(result["text"], "必要な枚数は 3 枚（継ぎ目 2 か所）")

    # 試験名: 負の値、0、数値でない値、無限大は拒否する
    def test_rejects_invalid_dimensions(self):
        # 負の部屋の縦
        with self.assertRaises(ValueError):
            carpet_piece_count(-400, 500, 182)
        # 0 のカーペットの幅
        with self.assertRaises(ValueError):
            carpet_piece_count(400, 500, 0)
        # 文字列は寸法として扱わない
        with self.assertRaises(ValueError):
            carpet_piece_count(400, "500", 182)
        # 無限大は寸法として扱わない
        with self.assertRaises(ValueError):
            carpet_piece_count(400, float("inf"), 182)


if __name__ == "__main__":
    unittest.main()
