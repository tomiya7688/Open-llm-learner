"""assist_ops_issue_aa の単体試験。"""

import unittest

from assist_ops_issue_aa import OPS, run_ema, run_memory_write


class OpsTableTest(unittest.TestCase):
    # {"責務":"操作表に2つの操作名が登録されていることを確認する","処理":["OPS のキー集合を取得する","期待する2つの名前と比較する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_registered_names(self):
        self.assertEqual(set(OPS.keys()), {"utility_ema", "utility_memory_write"})

    # {"責務":"操作表の関数が正しい実装に対応することを確認する","処理":["OPS の値を取り出す","run_ema・run_memory_write と同一か確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_table_maps_to_functions(self):
        self.assertIs(OPS["utility_ema"], run_ema)
        self.assertIs(OPS["utility_memory_write"], run_memory_write)


class RunEmaTest(unittest.TestCase):
    # {"責務":"EMA 操作が正しい結果を返すことを確認する","処理":["state=0・x=4・rate=0.25 で実行する","state=1.0 が返るか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_returns_state(self):
        self.assertEqual(run_ema({"state": 0.0, "x": 4.0, "rate": 0.25}), {"state": 1.0})

    # {"責務":"params が dict でない時に TypeError になることを確認する","処理":["list を渡す","TypeError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_ema([1, 2, 3])

    # {"責務":"必要キーが無い時に日本語の ValueError になることを確認する","処理":["rate を欠いた dict で実行する","ValueError と日本語メッセージを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_missing_key_raises_japanese_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            run_ema({"state": 0.0, "x": 1.0})
        self.assertIn("必要なキーがありません", str(ctx.exception))
        self.assertIn("rate", str(ctx.exception))

    # {"責務":"不正な rate が下位関数の ValueError として伝わることを確認する","処理":["rate=2.0 で実行する","ValueError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_invalid_rate_propagates(self):
        with self.assertRaises(ValueError):
            run_ema({"state": 0.0, "x": 1.0, "rate": 2.0})


class RunMemoryWriteTest(unittest.TestCase):
    # {"責務":"メモリ書き込み操作が正しい結果を返すことを確認する","処理":["空の memory に a を書く","memory キーの辞書が返るか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_returns_memory(self):
        result = run_memory_write({"memory": {}, "key": "a", "value": 1, "capacity": 3})
        self.assertEqual(result, {"memory": {"a": 1}})

    # {"責務":"操作が入力の memory を変更しないことを確認する","処理":["memory を渡して実行する","元の dict が変わっていないか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"変わっていれば失敗"}
    def test_does_not_mutate_input(self):
        original = {"a": 1}
        run_memory_write({"memory": original, "key": "b", "value": 2, "capacity": 5})
        self.assertEqual(original, {"a": 1})

    # {"責務":"容量超過時に古いキーが落ちることを確認する","処理":["容量1で既存キーに別キーを書く","新しいキーだけ残るか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_capacity_applied(self):
        result = run_memory_write({"memory": {"a": 1}, "key": "b", "value": 2, "capacity": 1})
        self.assertEqual(result, {"memory": {"b": 2}})

    # {"責務":"params が dict でない時に TypeError になることを確認する","処理":["文字列を渡す","TypeError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_memory_write("memory")

    # {"責務":"必要キーが無い時に日本語の ValueError になることを確認する","処理":["capacity を欠いた dict で実行する","ValueError と日本語メッセージを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_missing_key_raises_japanese_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            run_memory_write({"memory": {}, "key": "a", "value": 1})
        self.assertIn("必要なキーがありません", str(ctx.exception))
        self.assertIn("capacity", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
