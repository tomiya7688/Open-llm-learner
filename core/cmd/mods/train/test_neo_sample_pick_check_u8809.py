import unittest

from neo_sample_pick_check_u8809 import neo_sample_pick_check_u8809


class NeoSamplePickCheckU8809Test(unittest.TestCase):
    # 正常系: 1 以上 20 以下は ok になることを確認する

    def test_accepts_one_and_twenty(self):
        self.assertEqual(neo_sample_pick_check_u8809(1), {"ok": True, "problems": []})
        self.assertEqual(neo_sample_pick_check_u8809(20), {"ok": True, "problems": []})

    # 範囲外: 0 と 20 超は problems に入ることを確認する

    def test_zero_is_out_of_range(self):
        self.assertEqual(
            neo_sample_pick_check_u8809(0),
            {"ok": False, "problems": ["サンプル数の範囲外"]},
        )

    def test_over_twenty_is_out_of_range(self):
        self.assertEqual(
            neo_sample_pick_check_u8809(21),
            {"ok": False, "problems": ["サンプル数の範囲外"]},
        )

    # 拒否系: 負の入力と型違いを確認する

    def test_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            neo_sample_pick_check_u8809(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_sample_pick_check_u8809(True)
        with self.assertRaises(TypeError):
            neo_sample_pick_check_u8809(5.0)


if __name__ == "__main__":
    unittest.main()
