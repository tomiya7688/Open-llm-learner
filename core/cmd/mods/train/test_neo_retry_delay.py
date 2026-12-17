"""neo_retry_delay の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_retry_delay import retry_delay


class TestRetryDelay(unittest.TestCase):
    # 正常系: base × 2^attempt で増え、cap で頭打ちになること
    def test_exponential_growth_capped(self):
        self.assertEqual(retry_delay(0, 1.0, 10.0), 1.0)
        self.assertEqual(retry_delay(3, 1.0, 10.0), 8.0)
        self.assertEqual(retry_delay(5, 1.0, 10.0), 10.0)

    # 正常系: 巨大な attempt でも桁あふれせず cap を返すこと
    def test_huge_attempt_returns_cap(self):
        self.assertEqual(retry_delay(100000, 2.0, 60.0), 60.0)

    # 拒否系: attempt が負なら ValueError
    def test_negative_attempt_raises_value_error(self):
        with self.assertRaises(ValueError):
            retry_delay(-1, 1.0, 10.0)

    # 拒否系: cap が base より小さければ ValueError
    def test_cap_below_base_raises_value_error(self):
        with self.assertRaises(ValueError):
            retry_delay(1, 5.0, 2.0)

    # 拒否系: bool の attempt は TypeError
    def test_bool_attempt_raises_type_error(self):
        with self.assertRaises(TypeError):
            retry_delay(True, 1.0, 10.0)


if __name__ == "__main__":
    unittest.main()
