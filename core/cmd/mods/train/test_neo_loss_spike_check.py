import unittest

from neo_loss_spike_check import neo_loss_spike_check


class NeoLossSpikeCheckTest(unittest.TestCase):
    # 正常系: 急上昇の有無と境界の扱いを確認する

    def test_small_change_is_ok(self):
        self.assertEqual(neo_loss_spike_check(1.0, 1.1), {"ok": True, "problems": []})

    def test_decrease_is_ok(self):
        self.assertTrue(neo_loss_spike_check(2.0, 0.5)["ok"])

    def test_exactly_double_is_ok(self):
        self.assertTrue(neo_loss_spike_check(1.0, 2.0)["ok"])

    def test_more_than_double_reports_spike(self):
        result = neo_loss_spike_check(1.0, 2.5)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["損失が急上昇"])

    def test_zero_previous_with_positive_loss_is_spike(self):
        self.assertFalse(neo_loss_spike_check(0.0, 0.1)["ok"])

    def test_zero_previous_with_zero_loss_is_ok(self):
        self.assertTrue(neo_loss_spike_check(0.0, 0.0)["ok"])

    def test_integer_inputs_are_accepted(self):
        self.assertFalse(neo_loss_spike_check(1, 3)["ok"])

    def test_same_loss_is_ok(self):
        self.assertTrue(neo_loss_spike_check(4.2, 4.2)["ok"])

    # 異常系: 型違いと範囲外を確認する

    def test_rejects_bool_previous(self):
        with self.assertRaises(TypeError):
            neo_loss_spike_check(True, 1.0)

    def test_rejects_bool_current(self):
        with self.assertRaises(TypeError):
            neo_loss_spike_check(1.0, False)

    def test_rejects_string_loss(self):
        with self.assertRaises(TypeError):
            neo_loss_spike_check(1.0, "2.0")

    def test_rejects_list_previous(self):
        with self.assertRaises(TypeError):
            neo_loss_spike_check([1.0], 1.0)

    def test_rejects_negative_previous(self):
        with self.assertRaises(ValueError):
            neo_loss_spike_check(-1.0, 1.0)

    def test_rejects_negative_loss(self):
        with self.assertRaises(ValueError):
            neo_loss_spike_check(1.0, -0.5)

    def test_rejects_nan_loss(self):
        with self.assertRaises(ValueError):
            neo_loss_spike_check(1.0, float("nan"))

    def test_rejects_infinite_previous(self):
        with self.assertRaises(ValueError):
            neo_loss_spike_check(float("inf"), 1.0)


if __name__ == "__main__":
    unittest.main()
