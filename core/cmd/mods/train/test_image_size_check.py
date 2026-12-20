# image_size_check の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"画像サイズ検査の正常な入力、境界値、不正な入力の振る舞いを試験する"}}
import unittest

from image_size_check import check_image_size


class CheckImageSizeTest(unittest.TestCase):
    # {"責務":{"CheckImageSizeTest":"check_image_size の正常、境界、不正入力の結果を試験する"}}

    # 試験名: 規則に合う寸法は問題なし
    def test_valid_size_returns_empty_list(self):
        # 8 の倍数で上限以内なら空リスト
        self.assertEqual(check_image_size(512, 768), [])
        self.assertEqual(check_image_size(2048, 2048), [])

    # 試験名: 幅と高さが 0 以下なら 1 以上の説明を返す
    def test_non_positive_dimension_reports_minimum(self):
        # 0 は倍数の判定に進まず、1 以上の説明だけ返す
        self.assertEqual(check_image_size(0, 64), ["幅は 1 以上にしてください"])
        self.assertEqual(check_image_size(64, -8), ["高さは 1 以上にしてください"])
        self.assertEqual(
            check_image_size(-8, 0),
            ["幅は 1 以上にしてください", "高さは 1 以上にしてください"],
        )

    # 試験名: 最大辺を超えると上限の説明を返す
    def test_over_max_side_reports_limit(self):
        # 2056 は 8 の倍数なので上限の説明だけ
        self.assertEqual(check_image_size(2056, 64), ["幅は 2048 以下にしてください"])
        self.assertEqual(check_image_size(64, 2056), ["高さは 2048 以下にしてください"])

    # 試験名: 倍数でないと倍数の説明を返し、上限超えとは両方返す
    def test_not_multiple_reports_multiple(self):
        # 100 は 8 の倍数ではない
        self.assertEqual(check_image_size(100, 64), ["幅は 8 の倍数にしてください"])
        # 2050 は上限超えかつ倍数ではない
        self.assertEqual(
            check_image_size(2050, 64),
            ["幅は 2048 以下にしてください", "幅は 8 の倍数にしてください"],
        )

    # 試験名: 上限ちょうど、1 の境界は問題なし
    def test_boundary_values_pass(self):
        # 最大辺ちょうどと、1 の寸法は、倍数を 1 にすれば通る
        self.assertEqual(check_image_size(2048, 8), [])
        self.assertEqual(check_image_size(2048, 1, multiple_of=1), [])
        self.assertEqual(check_image_size(1, 2048, multiple_of=1), [])
        # 上限を 1 ずらすと超える
        self.assertEqual(check_image_size(2049, 8, max_side=2048, multiple_of=1), ["幅は 2048 以下にしてください"])

    # 試験名: 引数で上限と倍数を変えられる
    def test_custom_max_side_and_multiple(self):
        # 上限 100、倍数 10 で検査する
        self.assertEqual(check_image_size(100, 90, max_side=100, multiple_of=10), [])
        self.assertEqual(check_image_size(105, 90, max_side=100, multiple_of=10),
                         ["幅は 100 以下にしてください", "幅は 10 の倍数にしてください"])
        self.assertEqual(check_image_size(64, 64, max_side=64, multiple_of=16), [])
        self.assertEqual(check_image_size(64, 72, max_side=64, multiple_of=16),
                         ["高さは 64 以下にしてください", "高さは 16 の倍数にしてください"])

    # 試験名: 幅と高さが int でなければ TypeError
    def test_non_int_dimension_raises_type_error(self):
        # 文字列、浮動小数、None はすべて拒否する
        with self.assertRaises(TypeError):
            check_image_size("512", 512)
        with self.assertRaises(TypeError):
            check_image_size(512.0, 512)
        with self.assertRaises(TypeError):
            check_image_size(512, None)

    # 試験名: bool は int でも拒否する
    def test_bool_is_rejected(self):
        # True は 1 として扱わず TypeError にする
        with self.assertRaises(TypeError):
            check_image_size(True, 8)
        with self.assertRaises(TypeError):
            check_image_size(8, False)

    # 試験名: multiple_of か max_side が 1 未満なら ValueError
    def test_invalid_parameters_raise_value_error(self):
        # 基準が 0 以下のときは判定できないので拒否する
        with self.assertRaises(ValueError):
            check_image_size(8, 8, multiple_of=0)
        with self.assertRaises(ValueError):
            check_image_size(8, 8, multiple_of=-8)
        with self.assertRaises(ValueError):
            check_image_size(8, 8, max_side=0)


if __name__ == "__main__":
    unittest.main()
