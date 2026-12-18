import unittest

from neo_early_stop_check_u8722 import neo_early_stop_check_u8722


class NeoEarlyStopCheckU8722Test(unittest.TestCase):
    # 正常系: 改善なし回数と忍耐回数の比較を確認する

    def test_below_patience_is_ok(self):
        self.assertEqual(
            neo_early_stop_check_u8722(0, 3), {"ok": True, "problems": []}
        )
        self.assertEqual(
            neo_early_stop_check_u8722(2, 3), {"ok": True, "problems": []}
        )

    def test_reaching_patience_is_early_stop(self):
        self.assertEqual(
            neo_early_stop_check_u8722(3, 3), {"ok": False, "problems": ["早期停止"]}
        )
        self.assertEqual(
            neo_early_stop_check_u8722(5, 3), {"ok": False, "problems": ["早期停止"]}
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_early_stop_check_u8722(-1, 3)
        with self.assertRaises(ValueError):
            neo_early_stop_check_u8722(0, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_early_stop_check_u8722(True, 3)
        with self.assertRaises(TypeError):
            neo_early_stop_check_u8722(1, 2.0)


if __name__ == "__main__":
    unittest.main()
