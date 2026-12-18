# 判断: 純粋関数の試験。副作用なし。

import unittest

from neo_data_license_check import neo_data_license_check


class TestNeoDataLicenseCheck(unittest.TestCase):
    # 正常系: 5 つの符号は ok
    def test_known_codes_are_ok(self):
        for code in ("own", "cc0", "cc_by", "cc_by_sa", "other"):
            self.assertEqual(neo_data_license_check(code), {"ok": True, "problems": []})

    # 問題系: それ以外の文字列は問題になる（ValueError ではない）
    def test_unknown_code_is_problem(self):
        for bad in ("mit", "CC0", ""):
            self.assertEqual(
                neo_data_license_check(bad),
                {"ok": False, "problems": ["ライセンスが不明"]},
            )

    # 型エラー: str 以外（bool を含む）は TypeError
    def test_non_str_raises_type_error(self):
        for bad in (None, 1, True, ["own"]):
            with self.assertRaises(TypeError):
                neo_data_license_check(bad)


if __name__ == "__main__":
    unittest.main()
