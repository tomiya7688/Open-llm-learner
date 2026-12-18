import unittest

from neo_hf_file_name_check import neo_hf_file_name_check


class NeoHfFileNameCheckTest(unittest.TestCase):
    # 正常系: 許可された文字だけの名前を確認する

    def test_accepts_allowed_name(self):
        self.assertEqual(neo_hf_file_name_check("model-00001_of-00002.safetensors"), {"ok": True, "problems": []})

    # 拒否系: 不正な文字と「..」を確認する

    def test_rejects_disallowed_characters(self):
        result = neo_hf_file_name_check("a/b.bin")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertFalse(neo_hf_file_name_check("a\n")["ok"])
        self.assertFalse(neo_hf_file_name_check("")["ok"])

    def test_rejects_double_dot(self):
        result = neo_hf_file_name_check("a..b")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_hf_file_name_check(None)


if __name__ == "__main__":
    unittest.main()
