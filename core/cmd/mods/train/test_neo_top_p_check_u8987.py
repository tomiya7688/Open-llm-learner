# neo_top_p_check_u8987（U8987）の試験。標準ライブラリの unittest だけを使う。
# {"責務": {"module": "top_p の範囲検査を、正常系・範囲境界・型エラーで試験する"}}
import unittest

from neo_top_p_check_u8987 import neo_top_p_check_u8987


class NeoTopPCheckTest(unittest.TestCase):
    # {"責務": {"NeoTopPCheckTest": "top_p の範囲検査の結果と拒否する入力を試験する"}}

    # 試験名: 範囲内の top_p は ok になる
    def test_inside_range_is_ok(self):
        # 0.9 の通常の値と、上端の 1 は ok になる
        self.assertEqual(neo_top_p_check_u8987(0.9), {"ok": True, "problems": []})
        self.assertEqual(neo_top_p_check_u8987(1), {"ok": True, "problems": []})

    # 試験名: 下端の 0 は範囲外、上端の 1.0 は ok になる
    def test_boundaries(self):
        # 0 より大きい必要があるので 0 は範囲外、1.0 は範囲内
        self.assertEqual(
            neo_top_p_check_u8987(0.0),
            {"ok": False, "problems": ["top_p が範囲外"]},
        )
        self.assertTrue(neo_top_p_check_u8987(1.0)["ok"])

    # 試験名: 範囲外の top_p は problems に理由が入る
    def test_outside_range_reports_problem(self):
        # 負の値と 1.0 を超える値は範囲外として扱う
        expected = {"ok": False, "problems": ["top_p が範囲外"]}
        self.assertEqual(neo_top_p_check_u8987(-0.5), expected)
        self.assertEqual(neo_top_p_check_u8987(1.01), expected)

    # 試験名: 数値でない値は TypeError になる
    def test_non_number_raises_type_error(self):
        # 文字列、None、bool は数値として扱わず TypeError になる
        with self.assertRaises(TypeError):
            neo_top_p_check_u8987("0.9")
        with self.assertRaises(TypeError):
            neo_top_p_check_u8987(None)
        with self.assertRaises(TypeError):
            neo_top_p_check_u8987(False)


if __name__ == "__main__":
    unittest.main()
