import unittest

from neo_offload_mode_check import neo_offload_mode_check


class NeoOffloadModeCheckTest(unittest.TestCase):
    # 正常系: 既知の退避モードが ok になることを確認する

    def test_none_mode_is_ok(self):
        self.assertEqual(neo_offload_mode_check("none"), {"ok": True, "problems": []})

    def test_cpu_mode_is_ok(self):
        self.assertEqual(neo_offload_mode_check("cpu"), {"ok": True, "problems": []})

    def test_disk_mode_is_ok(self):
        self.assertEqual(neo_offload_mode_check("disk"), {"ok": True, "problems": []})

    def test_result_has_ok_and_problems_keys(self):
        self.assertEqual(set(neo_offload_mode_check("cpu").keys()), {"ok", "problems"})

    def test_problems_is_empty_list_when_ok(self):
        self.assertEqual(neo_offload_mode_check("disk")["problems"], [])

    def test_ok_is_bool_true(self):
        self.assertIs(neo_offload_mode_check("none")["ok"], True)

    def test_unknown_mode_is_not_ok(self):
        self.assertEqual(neo_offload_mode_check("nvme"), {"ok": False, "problems": ["未知の退避モード"]})

    def test_uppercase_is_not_accepted(self):
        self.assertFalse(neo_offload_mode_check("CPU")["ok"])

    # 異常系: 型違いと空文字の扱いを確認する

    def test_empty_string_is_unknown(self):
        self.assertFalse(neo_offload_mode_check("")["ok"])

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_check(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_check(0)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_check(False)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_check(["disk"])

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_check(b"disk")

    def test_whitespace_padded_is_unknown(self):
        self.assertFalse(neo_offload_mode_check("disk ")["ok"])

    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_check({"mode": "disk"})


if __name__ == "__main__":
    unittest.main()
