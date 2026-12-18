import unittest

from neo_hf_token_shape_check import neo_hf_token_shape_check


class NeoHfTokenShapeCheckTest(unittest.TestCase):
    # 正常系: 接頭辞と長さが条件を満たす場合を確認する

    def test_accepts_prefix_and_min_length(self):
        self.assertTrue(neo_hf_token_shape_check("hf_abcdefgh"))
        self.assertTrue(neo_hf_token_shape_check("hf_" + "x" * 20))

    # 拒否系: 条件外の値と型違いを確認する

    def test_rejects_wrong_prefix_or_short(self):
        self.assertFalse(neo_hf_token_shape_check("xx_abcdefgh"))
        self.assertFalse(neo_hf_token_shape_check("hf_abcdef"))
        self.assertFalse(neo_hf_token_shape_check(""))

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_hf_token_shape_check(None)
        with self.assertRaises(TypeError):
            neo_hf_token_shape_check(12345)


if __name__ == "__main__":
    unittest.main()
