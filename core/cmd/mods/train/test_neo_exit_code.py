# neo_exit_code の試験。ok から終了の符号を決める正常系と、不正な辞書の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_exit_code import exit_code


# {"責務":{"ExitCodeTest":"exit_code の成功・失敗の符号、鍵の欠落、型違いの拒否を確かめる"},
#  "処理":["ok が True の時 0 を確かめる","ok が False の時 1 を確かめる","ok 以外の鍵は無視されることを確かめる","鍵の欠落・ok の型違い・dict でない値を拒否するか確かめる"]}
class ExitCodeTest(unittest.TestCase):
    # 正常: ok が True なら 0
    def test_ok_true_returns_zero(self):
        self.assertEqual(exit_code({"ok": True}), 0)

    # 正常: ok が False なら 1
    def test_ok_false_returns_one(self):
        self.assertEqual(exit_code({"ok": False}), 1)

    # 正常: ok 以外の鍵は符号に影響しない
    def test_other_keys_ignored(self):
        self.assertEqual(exit_code({"ok": True, "error": "x"}), 0)

    # 拒否: ok の鍵が無ければ ValueError
    def test_missing_ok_rejected(self):
        with self.assertRaises(ValueError):
            exit_code({"error": "x"})

    # 拒否: ok が bool でなければ ValueError（int の 1 を含む）
    def test_non_bool_ok_rejected(self):
        with self.assertRaises(ValueError):
            exit_code({"ok": 1})
        with self.assertRaises(ValueError):
            exit_code({"ok": "true"})

    # 拒否: dict でなければ TypeError
    def test_non_dict_rejected(self):
        with self.assertRaises(TypeError):
            exit_code(True)
        with self.assertRaises(TypeError):
            exit_code(["ok"])


if __name__ == "__main__":
    unittest.main()
