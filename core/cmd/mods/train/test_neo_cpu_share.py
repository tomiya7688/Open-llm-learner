# neo_cpu_share の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"使うコア数の切り捨て、最低 1・最大の範囲、不正な入力の拒否を試験する"}}
import unittest

from neo_cpu_share import cores_for_share


class CoresForShareTest(unittest.TestCase):
    # {"責務":{"CoresForShareTest":"cores_for_share の正常な計算と、拒否する入力を試験する"}}

    # 試験名: 使用率に応じて小数を切り捨てたコア数を返す
    def test_fraction_is_floored(self):
        # 全 10 コアの 25.0% は 2.5 なので 2 になる
        self.assertEqual(cores_for_share(10, 25.0), 2)
        # 全 4 コアの 99.9% は 3.996 なので 3 になる
        self.assertEqual(cores_for_share(4, 99.9), 3)

    # 試験名: 0% でも最低 1 コア、100% なら全コア数を返す
    def test_bounds_min_one_max_total(self):
        self.assertEqual(cores_for_share(8, 0), 1)
        self.assertEqual(cores_for_share(8, 100), 8)
        self.assertEqual(cores_for_share(8, 50), 4)

    # 試験名: 0 以下のコア数や範囲外の使用率は ValueError にする
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            cores_for_share(0, 50)
        with self.assertRaises(ValueError):
            cores_for_share(8, 100.5)
        with self.assertRaises(ValueError):
            cores_for_share(8, -1)

    # 試験名: 型が違う値（bool・文字列）は TypeError にする
    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            cores_for_share(True, 50)
        with self.assertRaises(TypeError):
            cores_for_share(8, True)
        with self.assertRaises(TypeError):
            cores_for_share(8, "50")

    # 試験名: NaN と無限大の使用率は ValueError にする
    def test_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            cores_for_share(8, float("nan"))
        with self.assertRaises(ValueError):
            cores_for_share(8, float("inf"))


if __name__ == "__main__":
    unittest.main()
