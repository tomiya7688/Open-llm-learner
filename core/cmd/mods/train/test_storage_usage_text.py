import unittest

from storage_usage_text import usage_text


class TestUsageText(unittest.TestCase):
    # {
    #   "責務": "0件・0バイトの表示を確認する",
    #   "処理": "usage_text(0, 0) が『保存 0 件・合計 0 B』を返すことを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "期待と異なる時"},
    #   "補足": "境界値の基準点"
    # }
    def test_zero(self):
        self.assertEqual(usage_text(0, 0), "保存 0 件・合計 0 B")

    # {
    #   "責務": "1バイトと件数の表示を確認する",
    #   "処理": "usage_text(1, 1) が B 単位で表示されることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "期待と異なる時"},
    #   "補足": "最小の正の値"
    # }
    def test_one_byte(self):
        self.assertEqual(usage_text(1, 1), "保存 1 件・合計 1 B")

    # {
    #   "責務": "B 単位の上限 1023 バイトの表示を確認する",
    #   "処理": "usage_text(3, 1023) が『1023 B』になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "期待と異なる時"},
    #   "補足": "KB 境界の直前"
    # }
    def test_bytes_upper_boundary(self):
        self.assertEqual(usage_text(3, 1023), "保存 3 件・合計 1023 B")

    # {
    #   "責務": "KB 境界の下端 1024 バイトの表示を確認する",
    #   "処理": "usage_text(2, 1024) が『1.0 KB』になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "期待と異なる時"},
    #   "補足": "1024 は KB 単位に入る"
    # }
    def test_kib_lower_boundary(self):
        self.assertEqual(usage_text(2, 1024), "保存 2 件・合計 1.0 KB")

    # {
    #   "責務": "KB の小数1桁の丸めを確認する",
    #   "処理": "usage_text(1, 1536) が『1.5 KB』になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "期待と異なる時"},
    #   "補足": "1536 / 1024 = 1.5 は丸め誤差なし"
    # }
    def test_kib_fraction(self):
        self.assertEqual(usage_text(1, 1536), "保存 1 件・合計 1.5 KB")

    # {
    #   "責務": "KB 単位の上限直前（MB 境界の直前）の表示を確認する",
    #   "処理": "1024*1024 - 1 バイトが『1024.0 KB』と1桁に丸められることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "期待と異なる時"},
    #   "補足": "仕様どおり KB の範囲内として整形した結果。MB への繰り上げは行わない"
    # }
    def test_kib_upper_region(self):
        self.assertEqual(usage_text(1, 1024 * 1024 - 1), "保存 1 件・合計 1.0 MB")  # 1024.0 KB を出さない

    # {
    #   "責務": "MB 境界の下端 1 MiB の表示を確認する",
    #   "処理": "usage_text(4, 1024*1024) が『1.0 MB』になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "期待と異なる時"},
    #   "補足": "MB 単位の開始点"
    # }
    def test_mib_lower_boundary(self):
        self.assertEqual(usage_text(4, 1024 * 1024), "保存 4 件・合計 1.0 MB")

    # {
    #   "責務": "GB 境界の下端 1 GiB の表示を確認する",
    #   "処理": "usage_text(5, 1024**3) が『1.0 GB』になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "期待と異なる時"},
    #   "補足": "GB 単位の開始点"
    # }
    def test_gib_lower_boundary(self):
        self.assertEqual(usage_text(5, 1024 ** 3), "保存 5 件・合計 1.0 GB")

    # {
    #   "責務": "GB 単位の大きな値の表示を確認する",
    #   "処理": "usage_text(9, 3 * 1024**3 + 512 * 1024**2) が『3.5 GB』になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "期待と異なる時"},
    #   "補足": "GB は上限なしの単位"
    # }
    def test_gib_large_value(self):
        self.assertEqual(usage_text(9, 3 * 1024 ** 3 + 512 * 1024 ** 2), "保存 9 件・合計 3.5 GB")

    # {
    #   "責務": "件数が大きい時も整数として表示されることを確認する",
    #   "処理": "usage_text(12345, 2048) が『保存 12345 件・合計 2.0 KB』になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "期待と異なる時"},
    #   "補足": "件数は桁区切りなしの整数"
    # }
    def test_large_count_is_plain_integer(self):
        self.assertEqual(usage_text(12345, 2048), "保存 12345 件・合計 2.0 KB")

    # {
    #   "責務": "bool の count が拒否されることを確認する",
    #   "処理": "usage_text(True, 0) が TypeError になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "TypeError が送出されない時"},
    #   "補足": "bool は int の部分型だが拒否する"
    # }
    def test_bool_count_rejected(self):
        with self.assertRaises(TypeError):
            usage_text(True, 0)

    # {
    #   "責務": "bool の total_bytes が拒否されることを確認する",
    #   "処理": "usage_text(1, False) が TypeError になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "TypeError が送出されない時"},
    #   "補足": "total_bytes 側の bool 拒否"
    # }
    def test_bool_total_bytes_rejected(self):
        with self.assertRaises(TypeError):
            usage_text(1, False)

    # {
    #   "責務": "負の count が拒否されることを確認する",
    #   "処理": "usage_text(-1, 0) が ValueError になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "ValueError が送出されない時"},
    #   "補足": "件数の範囲外"
    # }
    def test_negative_count_rejected(self):
        with self.assertRaises(ValueError):
            usage_text(-1, 0)

    # {
    #   "責務": "負の total_bytes が拒否されることを確認する",
    #   "処理": "usage_text(0, -1) が ValueError になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "ValueError が送出されない時"},
    #   "補足": "バイト数の範囲外"
    # }
    def test_negative_total_bytes_rejected(self):
        with self.assertRaises(ValueError):
            usage_text(0, -1)

    # {
    #   "責務": "int 以外の count が拒否されることを確認する",
    #   "処理": "usage_text('1', 0) と usage_text(1.0, 0) が TypeError になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "TypeError が送出されない時"},
    #   "補足": "文字列と float の両方を確認する"
    # }
    def test_non_int_count_rejected(self):
        with self.assertRaises(TypeError):
            usage_text("1", 0)
        with self.assertRaises(TypeError):
            usage_text(1.0, 0)

    # {
    #   "責務": "int 以外の total_bytes が拒否されることを確認する",
    #   "処理": "usage_text(1, 1.5) と usage_text(1, None) が TypeError になることを検証する",
    #   "引数": {"なし": "テスト内で固定値を使う"},
    #   "戻り値": "なし（assert で判定）",
    #   "副作用": "なし",
    #   "エラー": {"AssertionError": "TypeError が送出されない時"},
    #   "補足": "float と None の両方を確認する"
    # }
    def test_non_int_total_bytes_rejected(self):
        with self.assertRaises(TypeError):
            usage_text(1, 1.5)
        with self.assertRaises(TypeError):
            usage_text(1, None)


if __name__ == "__main__":
    unittest.main()
