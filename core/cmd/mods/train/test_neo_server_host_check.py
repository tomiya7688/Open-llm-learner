import unittest

from neo_server_host_check import neo_server_host_check


class NeoServerHostCheckTest(unittest.TestCase):
    # 正常系: 対応する 3 つの宛先は ok

    def test_accepts_supported_hosts(self):
        for host in ("local", "localhost", "0.0.0.0"):
            with self.subTest(host=host):
                self.assertEqual(neo_server_host_check(host), {"ok": True, "problems": []})

    # 範囲境界: 大文字や近い値は完全一致でないので未対応

    def test_rejects_unsupported_hosts(self):
        self.assertEqual(neo_server_host_check("127.0.0.1")["problems"], ["宛先が未対応"])
        self.assertFalse(neo_server_host_check("LOCAL")["ok"])
        self.assertFalse(neo_server_host_check("")["ok"])

    # 拒否系: 型違い（bool を含む）は TypeError

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_server_host_check(True)
        with self.assertRaises(TypeError):
            neo_server_host_check(None)


if __name__ == "__main__":
    unittest.main()
