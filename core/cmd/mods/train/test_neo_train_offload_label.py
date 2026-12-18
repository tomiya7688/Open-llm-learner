# neo_train_offload_label（U9411）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_train_offload_label import neo_train_offload_label


class NeoTrainOffloadLabelTest(unittest.TestCase):
    # none・cpu・disk を表示名に変え、型違いと定義外の値を拒否することを試験する

    # 試験名: 3 つの方式がそれぞれの表示名になる
    def test_known_modes_have_labels(self):
        self.assertEqual(neo_train_offload_label("none"), "退避なし")
        self.assertEqual(neo_train_offload_label("cpu"), "CPU へ退避")
        self.assertEqual(neo_train_offload_label("disk"), "ディスクへ退避")

    # 試験名: 定義にない文字列は ValueError
    def test_unknown_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_train_offload_label("gpu")

    # 試験名: 文字列以外は TypeError
    def test_non_string_raises_type_error(self):
        for value in (None, 1, True):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_train_offload_label(value)


if __name__ == "__main__":
    unittest.main()
