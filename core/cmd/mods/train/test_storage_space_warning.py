# 保存先の空き容量の警告（Q106）の試験。足りる・足りない・境界・不正な入力を確かめる。

import unittest

from storage_space_warning import storage_space_warning


# {"責務":{"StorageSpaceWarningTest":"storage_space_warning の判定と不正な入力の扱いを試験する"},
#  "処理":["足りる場合は None を返すことを確かめる","足りない場合は警告文の内容を確かめる","不正な入力は ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
class StorageSpaceWarningTest(unittest.TestCase):
    # 空き容量が十分にあれば警告しない
    def test_enough_space_returns_none(self):
        self.assertIsNone(storage_space_warning(1000, 500))

    # 必要量と余裕を合わせた量と同じなら足りているとみなす（2 進の誤差を避けて整数の余裕で確かめる）
    def test_exact_boundary_returns_none(self):
        self.assertIsNone(storage_space_warning(200, 100, margin=1.0))
        self.assertIsNone(storage_space_warning(100, 100, margin=0.0))

    # 余裕を含めた量に一つ足りなければ警告する
    def test_just_below_boundary_warns(self):
        self.assertIsNotNone(storage_space_warning(199, 100, margin=1.0))
        self.assertIsNotNone(storage_space_warning(99, 100, margin=0.0))

    # 足りない場合の文は、空き・必要・余裕の値を含む
    def test_warning_message_contents(self):
        message = storage_space_warning(100, 1000)
        self.assertEqual(
            message,
            "保存先の空きが足りません。空き 100 バイト、必要 1000 バイト（余裕 10%）",
        )

    # 余裕の割合を変えると、文の中の割合も変わる
    def test_message_shows_margin_percent(self):
        message = storage_space_warning(0, 50, margin=0.25)
        self.assertIn("余裕 25%", message)

    # 既定の余裕は 0.1 である
    def test_default_margin_is_ten_percent(self):
        # 100 * 1.1 は約 110 なので、111 は足り、109 は足りない
        self.assertIsNone(storage_space_warning(111, 100))
        self.assertIsNotNone(storage_space_warning(109, 100))

    # 必要量が 0 なら、空きが 0 でも足りているとみなす
    def test_zero_needed_is_always_enough(self):
        self.assertIsNone(storage_space_warning(0, 0))

    # 空き容量が負の数は ValueError
    def test_negative_free_raises(self):
        with self.assertRaises(ValueError):
            storage_space_warning(-1, 10)

    # 必要な容量が負の数は ValueError
    def test_negative_needed_raises(self):
        with self.assertRaises(ValueError):
            storage_space_warning(10, -1)

    # 整数でない値は ValueError
    def test_non_int_raises(self):
        with self.assertRaises(ValueError):
            storage_space_warning(1.5, 10)
        with self.assertRaises(ValueError):
            storage_space_warning(10, "10")
        with self.assertRaises(ValueError):
            storage_space_warning(None, 10)

    # 真偽値は整数として扱わず、ValueError
    def test_bool_raises(self):
        with self.assertRaises(ValueError):
            storage_space_warning(True, 10)
        with self.assertRaises(ValueError):
            storage_space_warning(10, False)

    # 余裕が負の数は ValueError
    def test_negative_margin_raises(self):
        with self.assertRaises(ValueError):
            storage_space_warning(10, 10, margin=-0.1)

    # 余裕が数でなければ ValueError（真偽値も含む）
    def test_non_numeric_margin_raises(self):
        with self.assertRaises(ValueError):
            storage_space_warning(10, 10, margin="0.1")
        with self.assertRaises(ValueError):
            storage_space_warning(10, 10, margin=True)

    # 余裕が NaN や無限大なら ValueError
    def test_non_finite_margin_raises(self):
        with self.assertRaises(ValueError):
            storage_space_warning(10, 10, margin=float("nan"))
        with self.assertRaises(ValueError):
            storage_space_warning(10, 10, margin=float("inf"))


if __name__ == "__main__":
    unittest.main()


class StorageSpaceBoundaryTest(unittest.TestCase):
    # {"責務": "余裕を加えた境界ちょうどの空き容量が足りていると判定されることを確かめる", "処理": "空き 110、必要 100、余裕 0.1 で警告が出ないことを検査する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "なし", "補足": "浮動小数の誤差の回帰試験"}
    def test_exact_boundary_is_enough(self):
        self.assertIsNone(storage_space_warning(110, 100, 0.1))
