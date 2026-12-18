# neo_temperature_check_u8986（U8986）の試験。標準ライブラリの unittest だけを使う。
# {"責務": {"module": "生成の温度の範囲検査を、正常系・範囲境界・型エラーで試験する"}}
import unittest

from neo_temperature_check_u8986 import neo_temperature_check_u8986


class NeoTemperatureCheckTest(unittest.TestCase):
    # {"責務": {"NeoTemperatureCheckTest": "温度の範囲検査の結果と拒否する入力を試験する"}}

    # 試験名: 範囲内の温度は ok になる
    def test_inside_range_is_ok(self):
        # 0.7 のような通常の値と、int の 1 は ok になる
        self.assertEqual(neo_temperature_check_u8986(0.7), {"ok": True, "problems": []})
        self.assertEqual(neo_temperature_check_u8986(1), {"ok": True, "problems": []})

    # 試験名: 両端の値は範囲に含まれる
    def test_boundaries_are_ok(self):
        # 0.0 と 2.0 はどちらも ok になる
        self.assertTrue(neo_temperature_check_u8986(0.0)["ok"])
        self.assertTrue(neo_temperature_check_u8986(2.0)["ok"])

    # 試験名: 範囲外の温度は problems に理由が入る
    def test_outside_range_reports_problem(self):
        # 負の値と 2.0 を超える値は範囲外として扱う
        expected = {"ok": False, "problems": ["温度が範囲外"]}
        self.assertEqual(neo_temperature_check_u8986(-0.1), expected)
        self.assertEqual(neo_temperature_check_u8986(2.01), expected)

    # 試験名: 数値でない値は TypeError になる
    def test_non_number_raises_type_error(self):
        # 文字列、None、bool は数値として扱わず TypeError になる
        with self.assertRaises(TypeError):
            neo_temperature_check_u8986("0.7")
        with self.assertRaises(TypeError):
            neo_temperature_check_u8986(None)
        with self.assertRaises(TypeError):
            neo_temperature_check_u8986(True)


if __name__ == "__main__":
    unittest.main()
