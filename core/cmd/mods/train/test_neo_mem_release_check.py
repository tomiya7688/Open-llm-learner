import unittest

from neo_mem_release_check import neo_mem_release_check


class MemReleaseCheckTest(unittest.TestCase):
    # 正常系: 既知の方針は ok になることを確認する

    def test_never_is_ok(self):
        self.assertEqual(neo_mem_release_check("never"), {"ok": True, "problems": []})

    def test_idle_is_ok(self):
        self.assertEqual(neo_mem_release_check("idle"), {"ok": True, "problems": []})

    def test_always_is_ok(self):
        self.assertEqual(neo_mem_release_check("always"), {"ok": True, "problems": []})

    def test_problems_empty_when_ok(self):
        self.assertEqual(neo_mem_release_check("idle")["problems"], [])

    def test_never_has_ok_true(self):
        self.assertTrue(neo_mem_release_check("never")["ok"])

    def test_always_has_ok_true(self):
        self.assertTrue(neo_mem_release_check("always")["ok"])

    def test_idle_has_ok_true(self):
        self.assertTrue(neo_mem_release_check("idle")["ok"])

    def test_result_is_dict(self):
        self.assertIsInstance(neo_mem_release_check("never"), dict)

    # 異常系: 未知の方針と型違いを確認する

    def test_unknown_policy_is_not_ok(self):
        self.assertEqual(
            neo_mem_release_check("sometimes"),
            {"ok": False, "problems": ["未知の解放方針"]},
        )

    def test_uppercase_is_not_ok(self):
        self.assertFalse(neo_mem_release_check("Never")["ok"])

    def test_empty_string_is_not_ok(self):
        self.assertFalse(neo_mem_release_check("")["ok"])

    def test_whitespace_is_not_ok(self):
        self.assertFalse(neo_mem_release_check(" idle")["ok"])

    def test_japanese_is_not_ok(self):
        self.assertFalse(neo_mem_release_check("解放")["ok"])

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_mem_release_check(1)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_mem_release_check(None)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_mem_release_check(False)


if __name__ == "__main__":
    unittest.main()
