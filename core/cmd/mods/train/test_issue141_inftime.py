"""issue141_inftime の単体試験。"""

import math
import unittest

from issue141_inftime import (
    adapt_steps,
    ema_update,
    generate_weights,
    read_memory,
    write_memory,
)


class EmaUpdateTest(unittest.TestCase):
    # {"責務":"EMA 更新の基本式を確認する","処理":["state=0・x=10・rate=0.5 で更新する","期待値 5.0 と比較する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_basic_formula(self):
        self.assertAlmostEqual(ema_update(0.0, 10.0, 0.5), 5.0)

    # {"責務":"rate=1 で観測値そのものになることを確認する","処理":["rate=1 で更新する","x と一致するか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_rate_one_takes_observation(self):
        self.assertEqual(ema_update(3.0, 7.0, 1.0), 7.0)

    # {"責務":"x と state が同じなら変化しないことを確認する","処理":["state と x を同じ値にして更新する","state と一致するか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_no_change_when_equal(self):
        self.assertEqual(ema_update(2.5, 2.5, 0.3), 2.5)

    # {"責務":"rate が 0 の時に値を受け付けないことを確認する","処理":["rate=0 で呼ぶ","ValueError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_rate_zero_rejected(self):
        with self.assertRaises(ValueError):
            ema_update(0.0, 1.0, 0.0)

    # {"責務":"rate が 1 を超える時に拒否することを確認する","処理":["rate=1.5 で呼ぶ","ValueError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_rate_above_one_rejected(self):
        with self.assertRaises(ValueError):
            ema_update(0.0, 1.0, 1.5)

    # {"責務":"非有限の入力を拒否することを確認する","処理":["x に inf・nan を入れて呼ぶ","ValueError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_non_finite_rejected(self):
        with self.assertRaises(ValueError):
            ema_update(0.0, math.inf, 0.5)
        with self.assertRaises(ValueError):
            ema_update(0.0, math.nan, 0.5)

    # {"責務":"bool を数値として受け付けないことを確認する","処理":["state に True を渡す","ValueError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_bool_rejected(self):
        with self.assertRaises(ValueError):
            ema_update(True, 1.0, 0.5)


class WriteMemoryTest(unittest.TestCase):
    # {"責務":"書き込みが新しい辞書を返し元を変えないことを確認する","処理":["空の辞書に書き込む","元の辞書が空のままか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"元が変わっていれば失敗"}
    def test_no_mutation(self):
        original = {}
        result = write_memory(original, "a", 1, 3)
        self.assertEqual(original, {})
        self.assertEqual(result, {"a": 1})

    # {"責務":"容量超過時に最古のキーが削除されることを確認する","処理":["容量2で3件書き込む","最古の a が消えているか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_drops_oldest_when_over_capacity(self):
        m = {}
        for k in ("a", "b", "c"):
            m = write_memory(m, k, k, 2)
        self.assertEqual(list(m.keys()), ["b", "c"])

    # {"責務":"既存キーの再書き込みで最新位置へ移ることを確認する","処理":["a・b を書き込む","a を再書き込みする","キー順が b, a になるか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_rewrite_moves_to_newest(self):
        m = write_memory({}, "a", 1, 5)
        m = write_memory(m, "b", 2, 5)
        m = write_memory(m, "a", 3, 5)
        self.assertEqual(list(m.keys()), ["b", "a"])
        self.assertEqual(m["a"], 3)

    # {"責務":"再書き込みで容量超過しないことを確認する","処理":["容量2で a・b を書く","a を再書き込みして件数が2のままか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"件数が違えば失敗"}
    def test_rewrite_does_not_exceed_capacity(self):
        m = write_memory({}, "a", 1, 2)
        m = write_memory(m, "b", 2, 2)
        m = write_memory(m, "a", 9, 2)
        self.assertEqual(len(m), 2)

    # {"責務":"容量 1 で最新の1件だけが残ることを確認する","処理":["容量1で a・b を書く","b だけ残るか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_capacity_one_keeps_latest(self):
        m = write_memory({"a": 1}, "b", 2, 1)
        self.assertEqual(m, {"b": 2})

    # {"責務":"容量 0 を拒否することを確認する","処理":["capacity=0 で呼ぶ","ValueError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_capacity_zero_rejected(self):
        with self.assertRaises(ValueError):
            write_memory({}, "a", 1, 0)

    # {"責務":"memory が dict でない時に TypeError になることを確認する","処理":["list を memory に渡す","TypeError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_non_dict_memory_rejected(self):
        with self.assertRaises(TypeError):
            write_memory([], "a", 1, 2)


class ReadMemoryTest(unittest.TestCase):
    # {"責務":"存在するキーの値を読めることを確認する","処理":["a=1 の辞書から a を読む","1 と一致するか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_existing_key(self):
        self.assertEqual(read_memory({"a": 1}, "a"), 1)

    # {"責務":"無いキーで既定値が返ることを確認する","処理":["存在しないキーを読む","既定値 None・指定した default が返るか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_missing_key_default(self):
        self.assertIsNone(read_memory({}, "x"))
        self.assertEqual(read_memory({}, "x", 42), 42)

    # {"責務":"memory が dict でない時に TypeError になることを確認する","処理":["文字列を memory に渡す","TypeError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_non_dict_rejected(self):
        with self.assertRaises(TypeError):
            read_memory("abc", "a")


class GenerateWeightsTest(unittest.TestCase):
    # {"責務":"生成式が仕様どおりであることを確認する","処理":["seed=[1.0, 2.0] と scale=0.5 で生成する","各成分を式で計算した値と比較する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_formula(self):
        got = generate_weights([1.0, 2.0], 0.5)
        self.assertAlmostEqual(got[0], 0.5 * math.sin(1.0 * 1))
        self.assertAlmostEqual(got[1], 0.5 * math.sin(2.0 * 2))

    # {"責務":"同じ入力に同じ出力を返すことを確認する","処理":["同じ入力で2回生成する","結果が等しいか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_deterministic(self):
        self.assertEqual(generate_weights([0.3, -1.2, 5.0], 2.0), generate_weights([0.3, -1.2, 5.0], 2.0))

    # {"責務":"出力の長さが入力と一致することを確認する","処理":["3要素の入力で生成する","長さ3か確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"長さが違えば失敗"}
    def test_length_matches(self):
        self.assertEqual(len(generate_weights([1, 2, 3], 1.0)), 3)

    # {"責務":"scale が 0 なら全成分が 0 になることを確認する","処理":["scale=0 で生成する","全要素が 0.0 か確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"非零があれば失敗"}
    def test_zero_scale(self):
        self.assertEqual(generate_weights([1.0, 2.0], 0.0), [0.0, 0.0])

    # {"責務":"空リストを拒否することを確認する","処理":["空リストを渡す","ValueError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_empty_seed_rejected(self):
        with self.assertRaises(ValueError):
            generate_weights([], 1.0)

    # {"責務":"非有限の scale を拒否することを確認する","処理":["scale=nan で呼ぶ","ValueError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_nan_scale_rejected(self):
        with self.assertRaises(ValueError):
            generate_weights([1.0], math.nan)


class AdaptStepsTest(unittest.TestCase):
    # {"責務":"履歴が空のとき 1 を返すことを確認する","処理":["空の履歴で呼ぶ","1 が返るか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_empty_history_returns_one(self):
        self.assertEqual(adapt_steps([], 5), 1)

    # {"責務":"履歴が1件のとき 1 を返すことを確認する","処理":["1件の履歴で呼ぶ","1 が返るか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_single_history_returns_one(self):
        self.assertEqual(adapt_steps([0.5], 5), 1)

    # {"責務":"直近2件の差が小さい時に収束として実行済みステップ数を返すことを確認する","処理":["差が 1e-5 の履歴で呼ぶ","履歴長から求めた値 2 が返るか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_converged_returns_taken_steps(self):
        self.assertEqual(adapt_steps([1.0, 0.5, 0.50001], 10), 2)

    # {"責務":"収束しない時に max_steps を返すことを確認する","処理":["差が大きい履歴で呼ぶ","max_steps が返るか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_not_converged_returns_max(self):
        self.assertEqual(adapt_steps([1.0, 0.5], 7), 7)

    # {"責務":"閾値 1e-4 を超える差では収束扱いにしないことを確認する","処理":["差が 2e-4 の履歴で呼ぶ","max_steps が返るか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_above_threshold_not_converged(self):
        self.assertEqual(adapt_steps([1.0, 1.0 + 2e-4], 4), 4)

    # {"責務":"収束時の戻り値が max_steps を超えないことを確認する","処理":["長い収束履歴で max_steps=2 として呼ぶ","2 が返るか確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"不一致なら失敗"}
    def test_converged_capped_by_max(self):
        self.assertEqual(adapt_steps([1.0, 1.0, 1.0, 1.0, 1.0], 2), 2)

    # {"責務":"max_steps が 0 の時に拒否することを確認する","処理":["max_steps=0 で呼ぶ","ValueError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_max_steps_zero_rejected(self):
        with self.assertRaises(ValueError):
            adapt_steps([1.0, 2.0], 0)

    # {"責務":"損失履歴に非有限値があれば拒否することを確認する","処理":["inf を含む履歴で呼ぶ","ValueError が出ることを確認する"],"引数":{"self":"テストケース"},"戻り値":"なし","エラー":"例外が出なければ失敗"}
    def test_non_finite_loss_rejected(self):
        with self.assertRaises(ValueError):
            adapt_steps([1.0, math.inf], 3)


if __name__ == "__main__":
    unittest.main()
