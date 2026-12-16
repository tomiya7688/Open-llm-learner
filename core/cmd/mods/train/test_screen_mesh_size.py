# screen_mesh_size（U5205）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"網戸の寸法の計算と、範囲外・作れない寸法の拒否を試験する"}}
import unittest

from screen_mesh_size import screen_mesh_size


class ScreenMeshSizeTest(unittest.TestCase):
    # {"責務":{"ScreenMeshSizeTest":"screen_mesh_size の計算結果と拒否する入力を試験する"}}

    # 試験名: 幅から 20 ミリメートル、高さから 15 ミリメートルを差し引く
    def test_subtracts_fixed_amounts(self):
        # 内寸 500 × 400 は網戸 480 × 385
        self.assertEqual(screen_mesh_size(500, 400), {"width_mm": 480, "height_mm": 385})
        # 内寸 100 × 50 は網戸 80 × 35
        self.assertEqual(screen_mesh_size(100, 50), {"width_mm": 80, "height_mm": 35})

    # 試験名: 差し引いた結果が 0 以下になる内寸は ValueError で拒否する
    def test_rejects_when_result_not_positive(self):
        with self.assertRaises(ValueError):
            screen_mesh_size(20, 100)
        with self.assertRaises(ValueError):
            screen_mesh_size(100, 15)

    # 試験名: 範囲外や数でない入力は ValueError で拒否する
    def test_rejects_out_of_range_or_invalid_input(self):
        with self.assertRaises(ValueError):
            screen_mesh_size(-1, 100)
        with self.assertRaises(ValueError):
            screen_mesh_size(100, 5001)
        with self.assertRaises(ValueError):
            screen_mesh_size(True, 100)
        with self.assertRaises(ValueError):
            screen_mesh_size("100", 100)
        with self.assertRaises(ValueError):
            screen_mesh_size(100, float("nan"))

    # 試験名: 結果は幅と高さの辞書でミリメートルの float で返す
    def test_result_is_dict_of_mm(self):
        result = screen_mesh_size(300, 200)
        # キーは width_mm と height_mm、単位はミリメートル
        self.assertEqual(set(result.keys()), {"width_mm", "height_mm"})
        self.assertIsInstance(result["width_mm"], float)
        self.assertEqual(result["height_mm"], 185.0)


if __name__ == "__main__":
    unittest.main()
