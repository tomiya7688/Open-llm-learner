# neo_mem_fit の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"収まる・収まらない・境界値、不正な型と範囲、0 の量を試験する"}}
import unittest

from neo_mem_fit import fits


class FitsTest(unittest.TestCase):
    # {"責務":{"FitsTest":"fits の判定結果と拒否する入力を試験する"}}

    # 試験名: 必要な量が上限以下なら収まる
    def test_fits_when_need_is_under_limit(self):
        self.assertEqual(fits(50, 100), {"fits": True, "limit_bytes": 85})

    # 試験名: 必要な量が上限を超えると収まらない
    def test_does_not_fit_when_need_is_over_limit(self):
        self.assertEqual(fits(86, 100), {"fits": False, "limit_bytes": 85})

    # 試験名: 上限とちょうど同じ量は収まる
    def test_exact_limit_fits(self):
        self.assertEqual(fits(85, 100), {"fits": True, "limit_bytes": 85})

    # 試験名: 余裕率を指定すると上限が変わる
    def test_custom_margin(self):
        self.assertEqual(fits(100, 100, margin=1.0), {"fits": True, "limit_bytes": 100})
        self.assertEqual(fits(100, 100, margin=0.5), {"fits": False, "limit_bytes": 50})

    # 試験名: 上限は小数を切り捨てた int になる
    def test_limit_is_truncated_int(self):
        result = fits(0, 10, margin=0.25)
        self.assertEqual(result["limit_bytes"], 2)
        self.assertIsInstance(result["limit_bytes"], int)

    # 試験名: 空の量（0 バイト）は 0 の必要量だけ収まる
    def test_zero_bytes(self):
        self.assertEqual(fits(0, 0), {"fits": True, "limit_bytes": 0})
        self.assertEqual(fits(1, 0), {"fits": False, "limit_bytes": 0})

    # 試験名: 負の量は ValueError になる
    def test_negative_bytes_raise_value_error(self):
        with self.assertRaises(ValueError):
            fits(-1, 10)
        with self.assertRaises(ValueError):
            fits(10, -1)

    # 試験名: 余裕率が範囲外（0 以下・1 超・NaN）なら ValueError になる
    def test_margin_out_of_range_raises_value_error(self):
        for bad in [0, 0.0, -0.1, 1.01, 2, float("nan")]:
            with self.subTest(margin=bad):
                with self.assertRaises(ValueError):
                    fits(1, 10, margin=bad)

    # 試験名: 整数でない量と bool は TypeError になる
    def test_non_int_bytes_raise_type_error(self):
        for bad in [1.5, "10", None, True]:
            with self.subTest(need=bad):
                with self.assertRaises(TypeError):
                    fits(bad, 10)
            with self.subTest(have=bad):
                with self.assertRaises(TypeError):
                    fits(10, bad)

    # 試験名: 文字列などの余裕率は TypeError になる
    def test_non_number_margin_raises_type_error(self):
        for bad in ["0.85", None, True]:
            with self.subTest(margin=bad):
                with self.assertRaises(TypeError):
                    fits(1, 10, margin=bad)
