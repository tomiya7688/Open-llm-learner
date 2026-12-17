# neo_load_policy の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。
# 判断: 試験は同じフォルダの neo_load_policy を import する（python3 -m unittest をこのフォルダで実行する前提）

import unittest

from neo_load_policy import load_policy


# {"責務":{"TestLoadPolicy":"load_policy の正常・不正な入力を確かめる"},
#  "処理":["idle・responding・full の結果を確かめる","CPU 数が 1 の時の下限を確かめる","不正な mode と cpu_count で例外が出ることを確かめる"],
#  "フィールド":{},
#  "補足":["unittest.TestCase を継承する"]}
class TestLoadPolicy(unittest.TestCase):

    # idle は CPU の半分（切り捨て）と GPU 0.8
    def test_idle_uses_half_cpu(self):
        self.assertEqual(load_policy("idle", 8), {"cpu_cores": 4, "gpu_share": 0.8})
        self.assertEqual(load_policy("idle", 7), {"cpu_cores": 3, "gpu_share": 0.8})

    # idle は CPU が 1 でも最低 1 コア
    def test_idle_minimum_one_core(self):
        self.assertEqual(load_policy("idle", 1), {"cpu_cores": 1, "gpu_share": 0.8})
        self.assertEqual(load_policy("idle", 2), {"cpu_cores": 1, "gpu_share": 0.8})

    # responding は CPU 数に関係なく 1 コアと GPU 0.5
    def test_responding_is_fixed(self):
        self.assertEqual(load_policy("responding", 16), {"cpu_cores": 1, "gpu_share": 0.5})
        self.assertEqual(load_policy("responding", 1), {"cpu_cores": 1, "gpu_share": 0.5})

    # full は全コアと GPU 1.0
    def test_full_uses_all(self):
        self.assertEqual(load_policy("full", 12), {"cpu_cores": 12, "gpu_share": 1.0})
        self.assertEqual(load_policy("full", 1), {"cpu_cores": 1, "gpu_share": 1.0})

    # 戻り値は辞書で、キーは cpu_cores と gpu_share だけ
    def test_result_keys(self):
        result = load_policy("full", 4)
        self.assertEqual(set(result.keys()), {"cpu_cores", "gpu_share"})
        self.assertIsInstance(result["cpu_cores"], int)
        self.assertIsInstance(result["gpu_share"], float)

    # 既定の3つ以外の mode は ValueError（空文字、大文字、前後の空白を含む）
    def test_unknown_mode_raises_value_error(self):
        for mode in ("", "IDLE", " full", "fast"):
            with self.assertRaises(ValueError):
                load_policy(mode, 4)

    # cpu_count が 1 未満は ValueError
    def test_cpu_count_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            load_policy("idle", 0)
        with self.assertRaises(ValueError):
            load_policy("full", -3)

    # mode が str でない、cpu_count が int でない（bool を含む）は TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            load_policy(None, 4)
        with self.assertRaises(TypeError):
            load_policy(b"idle", 4)
        with self.assertRaises(TypeError):
            load_policy("idle", 4.0)
        with self.assertRaises(TypeError):
            load_policy("idle", "4")
        with self.assertRaises(TypeError):
            load_policy("idle", True)


if __name__ == "__main__":
    unittest.main()
