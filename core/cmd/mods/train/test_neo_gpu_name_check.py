import unittest

from neo_gpu_name_check import gpu_name_check


class GpuNameCheckTest(unittest.TestCase):
    # 正常系: 問題が無い名前を確認する

    def test_normal_name_is_ok(self):
        self.assertEqual(
            gpu_name_check("NVIDIA RTX 4090"), {"ok": True, "problems": []}
        )

    # 境界値: 文字数の上限を確認する

    def test_sixty_characters_is_ok(self):
        self.assertTrue(gpu_name_check("G" * 60)["ok"])

    def test_sixty_one_characters_is_too_long(self):
        result = gpu_name_check("G" * 61)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 問題系: 空と制御文字を確認する

    def test_empty_and_blank_names_are_rejected(self):
        self.assertEqual(gpu_name_check("")["problems"], ["名前が空です"])
        self.assertEqual(gpu_name_check("   ")["problems"], ["名前が空です"])

    def test_control_characters_are_rejected(self):
        self.assertFalse(gpu_name_check("A\tB")["ok"])
        self.assertFalse(gpu_name_check("A\x7fB")["ok"])

    def test_multiple_problems_are_all_listed(self):
        result = gpu_name_check("\x01" * 61)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 拒否系: 文字列以外を確認する

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            gpu_name_check(None)
        with self.assertRaises(TypeError):
            gpu_name_check(1)


if __name__ == "__main__":
    unittest.main()
