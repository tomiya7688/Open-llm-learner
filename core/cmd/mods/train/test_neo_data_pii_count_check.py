import json
import unittest

from neo_data_pii_count_check import neo_data_pii_count_check


class NeoDataPiiCountCheckTest(unittest.TestCase):
    # 正常系: 0 件のときは合格になる

    def test_zero_is_ok(self):
        self.assertEqual(neo_data_pii_count_check(0), {"ok": True, "problems": []})

    # 異常系: 1 件以上は問題として返る

    def test_one_is_not_ok(self):
        self.assertEqual(neo_data_pii_count_check(1), {"ok": False, "problems": ["個人情報の疑いあり"]})

    def test_large_count_is_not_ok(self):
        self.assertFalse(neo_data_pii_count_check(1000)["ok"])

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_pii_count_check(-1)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_pii_count_check(1.0)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_pii_count_check("0")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_pii_count_check(False)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_pii_count_check(None)

    def test_comment_json_is_valid(self):
        with open(__file__.replace("test_", ""), encoding="utf-8") as f:
            line = [ln for ln in f if ln.startswith("# {")][0]
        self.assertIsInstance(json.loads(line[1:]), dict)


if __name__ == "__main__":
    unittest.main()
