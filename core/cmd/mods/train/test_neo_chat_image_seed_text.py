# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_seed_text import neo_chat_image_seed_text


class NeoChatImageSeedTextTest(unittest.TestCase):
    # 正常系: 種 0 は「種 0」
    def test_zero_seed_text(self):
        self.assertEqual(neo_chat_image_seed_text(0), "種 0")

    # 正常系: 正の種は「種 N」
    def test_positive_seed_text(self):
        self.assertEqual(neo_chat_image_seed_text(42), "種 42")

    # 境界: 上限を超える大きな種も表示する（上限の検査は別関数の役目）
    def test_large_seed_text(self):
        self.assertEqual(neo_chat_image_seed_text(2**32), "種 4294967296")

    # 値エラー: 負の種は ValueError
    def test_negative_seed_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_seed_text(-1)

    # 型エラー: None は TypeError
    def test_none_seed_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_seed_text(None)

    # 型エラー: bool は int として扱わず TypeError
    def test_bool_seed_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_seed_text(True)


if __name__ == "__main__":
    unittest.main()
