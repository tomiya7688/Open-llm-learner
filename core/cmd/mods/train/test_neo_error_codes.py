"""neo_error_codes の試験。外部接続・ファイル書き込みは行わない。"""

import unittest

from neo_error_codes import known_error_codes


class KnownErrorCodesNormalTest(unittest.TestCase):
    """正常系の試験。"""

    def test_codes_are_in_fixed_order_and_count(self):
        # 符号は固定順で、件数は 4 件
        codes = known_error_codes()
        self.assertEqual(
            codes,
            ["layer_rule", "tier_mismatch", "signature_mismatch", "resource_over"],
        )
        self.assertEqual(len(codes), 4)

    def test_returned_list_is_independent_per_call(self):
        # 返された list を書き換えても、次の呼び出しの結果は変わらない
        first = known_error_codes()
        first.append("changed")
        self.assertEqual(len(known_error_codes()), 4)


class KnownErrorCodesRejectTest(unittest.TestCase):
    """拒否系の試験。引数を取らないため、引数を渡すと TypeError になることを確かめる。"""

    def test_positional_argument_raises_type_error(self):
        # 位置引数を渡すと TypeError
        with self.assertRaises(TypeError):
            known_error_codes(1)

    def test_keyword_argument_raises_type_error(self):
        # キーワード引数を渡すと TypeError
        with self.assertRaises(TypeError):
            known_error_codes(scope="all")


if __name__ == "__main__":
    unittest.main()
