# neo_top_k_check_u8988（U8988）の試験。標準ライブラリの unittest だけを使う。
# {"責務": {"module": "top_k の検査を、正常系・0 の扱い・負の値・型エラーで試験する"}}
import unittest

from neo_top_k_check_u8988 import neo_top_k_check_u8988


class NeoTopKCheckTest(unittest.TestCase):
    # {"責務": {"NeoTopKCheckTest": "top_k の検査結果と拒否する入力を試験する"}}

    # 試験名: 正の値は ok になる
    def test_positive_is_ok(self):
        # 40 のような通常の値は ok になる
        self.assertEqual(neo_top_k_check_u8988(40), {"ok": True, "problems": []})

    # 試験名: 0 は無効の意味で ok になる（境界）
    def test_zero_is_ok(self):
        # 0 は範囲の下端として ok になる
        self.assertEqual(neo_top_k_check_u8988(0), {"ok": True, "problems": []})

    # 試験名: 負の値は problems に理由が入る
    def test_negative_reports_problem(self):
        # -1 は範囲外として扱う
        self.assertEqual(
            neo_top_k_check_u8988(-1),
            {"ok": False, "problems": ["top_k が範囲外"]},
        )

    # 試験名: int 以外は TypeError になる
    def test_non_int_raises_type_error(self):
        # 小数、文字列、bool は int として扱わず TypeError になる
        with self.assertRaises(TypeError):
            neo_top_k_check_u8988(1.0)
        with self.assertRaises(TypeError):
            neo_top_k_check_u8988("40")
        with self.assertRaises(TypeError):
            neo_top_k_check_u8988(True)


if __name__ == "__main__":
    unittest.main()
