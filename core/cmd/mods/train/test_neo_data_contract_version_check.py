# 判断: 純粋関数の試験。副作用なし。

import unittest

from neo_data_contract_version_check import neo_data_contract_version_check


class TestNeoDataContractVersionCheck(unittest.TestCase):
    # 正常系: 「数字.数字」の形は ok になる
    def test_numeric_dot_numeric_is_ok(self):
        self.assertEqual(
            neo_data_contract_version_check("1.0"),
            {"ok": True, "problems": []},
        )
        self.assertTrue(neo_data_contract_version_check("12.345")["ok"])

    # 境界: 余計な文字・欠け・ピリオドの数の違いは「契約の版が不正」
    def test_malformed_version_reports_problem(self):
        for bad in ("1", "1.", ".1", "1.0.0", "v1.0", "1.0 ", "", "1,0"):
            self.assertEqual(
                neo_data_contract_version_check(bad),
                {"ok": False, "problems": ["契約の版が不正"]},
            )

    # 型エラー: str 以外（bool を含む）は TypeError
    def test_non_str_raises_type_error(self):
        for bad in (1.0, None, True, ["1.0"]):
            with self.assertRaises(TypeError):
                neo_data_contract_version_check(bad)


if __name__ == "__main__":
    unittest.main()
