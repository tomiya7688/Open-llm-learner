# choose_storage_strategy の試験（R04・#169、設計書 17.4）。
# 外部への通信・ファイルの読み書きは行わず、入力だけで結果が決まることを確かめる。
# {"責務":{"module":"保存か再計算かの選択規則と不正入力の拒否を確かめる"},
#  "処理":["正常系: 読込が速い時は store、遅い時は recompute","境界: 同じ時間は store","異常系: 型違いは TypeError、負の値と NaN は ValueError"]}
import unittest

from storage_strategy import choose_storage_strategy


# {"責務":{"StorageStrategyTest":"choose_storage_strategy の規則と入力検査を試験する"},
#  "処理":["規則どおりの結果を確かめる","境界値（同じ時間）を確かめる","不正な型と値で例外が出ることを確かめる"],
#  "補足":"1 GB は 1e9 バイトとして扱う。読込時間 = size / 1e9 * load_s_per_gb。"}
class StorageStrategyTest(unittest.TestCase):
    # 読込時間が再計算時間より短ければ store
    def test_store_when_load_is_faster(self):
        # 2 GB × 1 秒/GB = 2 秒 < 10 秒
        self.assertEqual(choose_storage_strategy(2_000_000_000, 10.0, 1.0), "store")

    # 読込時間が再計算時間より長ければ recompute
    def test_recompute_when_load_is_slower(self):
        # 2 GB × 10 秒/GB = 20 秒 > 5 秒
        self.assertEqual(choose_storage_strategy(2_000_000_000, 5.0, 10.0), "recompute")

    # 同じ時間なら store（境界値）
    def test_equal_time_chooses_store(self):
        # 1 GB × 3 秒/GB = 3 秒 == 3 秒
        self.assertEqual(choose_storage_strategy(1_000_000_000, 3.0, 3.0), "store")

    # サイズが 0 なら読込時間は 0 で、再計算時間が 0 でも store
    def test_zero_size_is_store(self):
        self.assertEqual(choose_storage_strategy(0, 0.0, 100.0), "store")

    # 読込の速度が 0 なら読込時間は 0 で store
    def test_zero_load_speed_is_store(self):
        self.assertEqual(choose_storage_strategy(5_000_000_000, 0.0, 0.0), "store")

    # 再計算時間が 0 で読込に時間がかかれば recompute
    def test_zero_recompute_is_recompute_when_load_takes_time(self):
        self.assertEqual(choose_storage_strategy(1, 0.0, 1.0), "recompute")

    # float の入力も数値として扱える
    def test_accepts_float_inputs(self):
        # 0.5 GB × 4.0 秒/GB = 2.0 秒 < 2.5 秒
        self.assertEqual(choose_storage_strategy(500_000_000, 2.5, 4.0), "store")

    # size_bytes が float なら TypeError
    def test_float_size_raises_type_error(self):
        with self.assertRaises(TypeError):
            choose_storage_strategy(1.0, 1.0, 1.0)

    # size_bytes が bool なら TypeError
    def test_bool_size_raises_type_error(self):
        with self.assertRaises(TypeError):
            choose_storage_strategy(True, 1.0, 1.0)

    # size_bytes が文字列なら TypeError
    def test_str_size_raises_type_error(self):
        with self.assertRaises(TypeError):
            choose_storage_strategy("100", 1.0, 1.0)

    # recompute_s が文字列なら TypeError
    def test_str_recompute_raises_type_error(self):
        with self.assertRaises(TypeError):
            choose_storage_strategy(100, "1.0", 1.0)

    # load_s_per_gb が bool なら TypeError
    def test_bool_load_raises_type_error(self):
        with self.assertRaises(TypeError):
            choose_storage_strategy(100, 1.0, False)

    # size_bytes が負なら ValueError
    def test_negative_size_raises_value_error(self):
        with self.assertRaises(ValueError):
            choose_storage_strategy(-1, 1.0, 1.0)

    # recompute_s が負なら ValueError
    def test_negative_recompute_raises_value_error(self):
        with self.assertRaises(ValueError):
            choose_storage_strategy(100, -0.1, 1.0)

    # load_s_per_gb が負なら ValueError
    def test_negative_load_raises_value_error(self):
        with self.assertRaises(ValueError):
            choose_storage_strategy(100, 1.0, -1.0)

    # NaN は ValueError
    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            choose_storage_strategy(100, float("nan"), 1.0)


if __name__ == "__main__":
    unittest.main()
