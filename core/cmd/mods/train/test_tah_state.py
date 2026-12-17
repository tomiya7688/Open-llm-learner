# tah_state の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"層ごとの値の保持・取り出し・破棄・件数、層の番号の検査を試験する"}}
import unittest

from tah_state import TahState


class TahStateTest(unittest.TestCase):
    # {"責務":{"TahStateTest":"TahState の正常・境界・不正の入力を試験する"}}

    # 正常な例: 値を入れて取り出せ、件数が増える
    def test_put_and_get(self):
        state = TahState()
        state.put(0, "a")
        state.put(2, "b")
        self.assertEqual(state.get(0), "a")
        self.assertEqual(state.get(2), "b")
        self.assertEqual(state.size(), 2)

    # 境界の例: 無い層は None を返し、同じ番号への put は上書きになる
    def test_missing_layer_is_none_and_put_overwrites(self):
        state = TahState()
        self.assertIsNone(state.get(5))
        state.put(1, "x")
        state.put(1, "y")
        self.assertEqual(state.get(1), "y")
        self.assertEqual(state.size(), 1)

    # 境界の例: reset で全部破棄され、件数が 0 に戻る
    def test_reset_clears_all(self):
        state = TahState()
        state.put(0, 1)
        state.put(1, 2)
        state.reset()
        self.assertEqual(state.size(), 0)
        self.assertIsNone(state.get(0))

    # 不正な例: 負の番号、整数でない番号（bool を含む）は ValueError
    def test_invalid_index_raises_value_error(self):
        state = TahState()
        with self.assertRaises(ValueError):
            state.put(-1, "a")
        with self.assertRaises(ValueError):
            state.get("0")
        with self.assertRaises(ValueError):
            state.put(True, "a")
        with self.assertRaises(ValueError):
            state.get(1.0)


if __name__ == "__main__":
    unittest.main()
