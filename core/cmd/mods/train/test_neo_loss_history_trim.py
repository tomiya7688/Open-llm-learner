import unittest

from neo_loss_history_trim import loss_history_trim


class LossHistoryTrimTest(unittest.TestCase):
    # {"責務": {"LossHistoryTrimTest": "loss_history_trim の末尾抽出・新しい list・拒否する入力を試験する"}}

    # 正常系: 末尾の抽出と引数の不変を確認する

    def test_keeps_tail(self):
        self.assertEqual(loss_history_trim([1.0, 2.0, 3.0, 4.0], 2), [3.0, 4.0])

    def test_keep_equal_to_length_returns_all(self):
        self.assertEqual(loss_history_trim([1.0, 2.0], 2), [1.0, 2.0])

    def test_keep_longer_than_list_returns_all(self):
        self.assertEqual(loss_history_trim([1.0, 2.0], 5), [1.0, 2.0])

    def test_keep_one_returns_last(self):
        self.assertEqual(loss_history_trim([1.0, 2.0, 3.0], 1), [3.0])

    def test_empty_list_returns_empty(self):
        self.assertEqual(loss_history_trim([], 3), [])

    def test_returns_new_list(self):
        source = [1.0, 2.0, 3.0]
        self.assertIsNot(loss_history_trim(source, 3), source)

    def test_original_list_is_not_modified(self):
        source = [1.0, 2.0, 3.0, 4.0]
        loss_history_trim(source, 2)
        self.assertEqual(source, [1.0, 2.0, 3.0, 4.0])

    def test_int_elements_are_accepted(self):
        self.assertEqual(loss_history_trim([1, 2, 3], 2), [2, 3])

    # 異常系: 保持件数の範囲外は ValueError、型違いは TypeError

    def test_keep_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            loss_history_trim([1.0], 0)

    def test_keep_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            loss_history_trim([1.0], -1)

    def test_losses_must_be_list(self):
        with self.assertRaises(TypeError):
            loss_history_trim((1.0, 2.0), 1)
        with self.assertRaises(TypeError):
            loss_history_trim(None, 1)

    def test_keep_must_be_int(self):
        with self.assertRaises(TypeError):
            loss_history_trim([1.0], True)
        with self.assertRaises(TypeError):
            loss_history_trim([1.0], 1.0)

    def test_element_must_be_number(self):
        with self.assertRaises(TypeError):
            loss_history_trim([1.0, "x"], 1)

    def test_bool_element_is_rejected(self):
        with self.assertRaises(TypeError):
            loss_history_trim([True], 1)

    def test_none_element_is_rejected(self):
        with self.assertRaises(TypeError):
            loss_history_trim([1.0, None], 1)

    def test_keep_none_is_rejected(self):
        with self.assertRaises(TypeError):
            loss_history_trim([1.0], None)


if __name__ == "__main__":
    unittest.main()
