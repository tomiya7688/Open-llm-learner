# test_neo_run_log.py: neo_run_log の試験。正常系と拒否系を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_run_log import make_run_log


# {"責務": {"MakeRunLogTest": "make_run_log の正常な記録、型違い、空の指紋、範囲外の値を確かめる"},
#  "処理": ["正しい入力で辞書の 3 つのキーと値が揃うことを確かめる", "整数の final_loss が float になることを確かめる", "型違いが TypeError になることを確かめる", "空の指紋・非有限・負の steps が ValueError になることを確かめる"]}
class MakeRunLogTest(unittest.TestCase):
    # 正常: 正しい入力で、指紋・steps・final_loss の辞書が返る
    def test_builds_record(self):
        record = make_run_log("abc123", {"steps": 100, "final_loss": 0.25})
        self.assertEqual(record, {"fingerprint": "abc123", "steps": 100, "final_loss": 0.25})

    # 正常: 整数の final_loss は float に直って返る
    def test_int_loss_becomes_float(self):
        record = make_run_log("fp", {"steps": 0, "final_loss": 2})
        self.assertEqual(record["final_loss"], 2.0)
        self.assertIsInstance(record["final_loss"], float)

    # 拒否: 指紋が str でないと TypeError、steps が bool だと TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            make_run_log(123, {"steps": 1, "final_loss": 1.0})
        with self.assertRaises(TypeError):
            make_run_log("fp", {"steps": True, "final_loss": 1.0})

    # 拒否: 空の指紋、無限大の final_loss、負の steps は ValueError
    def test_bad_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            make_run_log("   ", {"steps": 1, "final_loss": 1.0})
        with self.assertRaises(ValueError):
            make_run_log("fp", {"steps": 1, "final_loss": float("inf")})
        with self.assertRaises(ValueError):
            make_run_log("fp", {"steps": -1, "final_loss": 1.0})


if __name__ == "__main__":
    unittest.main()
