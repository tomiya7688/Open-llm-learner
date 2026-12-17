# neo_host_scope の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ローカルと外部のホストの判定・空と型違いの拒否を試験する"}}
import unittest

from neo_host_scope import host_scope


class HostScopeTest(unittest.TestCase):
    # {"責務":{"HostScopeTest":"host_scope の判定結果と拒否する入力を試験する"}}

    # 試験名: localhost・127.0.0.1・::1 はこのマシン限りになる
    def test_local_hosts_are_local_scope(self):
        self.assertEqual(host_scope("localhost"), "このマシン限り")
        self.assertEqual(host_scope("127.0.0.1"), "このマシン限り")
        self.assertEqual(host_scope("::1"), "このマシン限り")

    # 試験名: それ以外のホストは外部に公開になる
    def test_other_hosts_are_public_scope(self):
        self.assertEqual(host_scope("example.com"), "外部に公開")
        self.assertEqual(host_scope("192.168.0.10"), "外部に公開")

    # 試験名: 空と空白のみは ValueError になる
    def test_empty_or_blank_host_is_rejected(self):
        with self.assertRaises(ValueError):
            host_scope("")
        with self.assertRaises(ValueError):
            host_scope("   ")

    # 試験名: str 以外は TypeError になる
    def test_non_str_host_is_rejected(self):
        with self.assertRaises(TypeError):
            host_scope(None)
        with self.assertRaises(TypeError):
            host_scope(127)


if __name__ == "__main__":
    unittest.main()
