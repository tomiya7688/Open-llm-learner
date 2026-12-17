# neo_cpu_pin の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"各モードのスレッド数、不正な入力の例外の透過、空の mode を試験する"}}
import unittest

from neo_cpu_pin import threads_for


class ThreadsForTest(unittest.TestCase):
    # {"責務":{"ThreadsForTest":"threads_for の戻り値と、load_policy から透過する例外を試験する"}}

    # 試験名: idle は CPU 数の半分（切り捨て）を返す
    def test_idle_returns_half_of_cpus(self):
        self.assertEqual(threads_for("idle", 8), 4)
        self.assertEqual(threads_for("idle", 7), 3)

    # 試験名: idle は CPU が 1 つでも最低 1 を返す
    def test_idle_keeps_at_least_one(self):
        self.assertEqual(threads_for("idle", 1), 1)

    # 試験名: responding は CPU 数に関係なく 1 を返す
    def test_responding_is_always_one(self):
        self.assertEqual(threads_for("responding", 1), 1)
        self.assertEqual(threads_for("responding", 64), 1)

    # 試験名: full は CPU 数をそのまま返す
    def test_full_returns_all_cpus(self):
        self.assertEqual(threads_for("full", 16), 16)

    # 試験名: 戻り値は int になる
    def test_returns_int(self):
        self.assertIsInstance(threads_for("idle", 6), int)

    # 試験名: 既定以外の mode（空文字を含む）は ValueError になる
    def test_unknown_mode_raises_value_error(self):
        for bad in ["", "FULL", " idle", "sleep"]:
            with self.subTest(mode=bad):
                with self.assertRaises(ValueError):
                    threads_for(bad, 4)

    # 試験名: cpu_count が 0 以下は ValueError になる
    def test_cpu_count_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            threads_for("full", 0)

    # 試験名: mode が str でない・cpu_count が int でない（bool を含む）は TypeError になる
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            threads_for(None, 4)
        with self.assertRaises(TypeError):
            threads_for("full", 4.0)
        with self.assertRaises(TypeError):
            threads_for("full", True)
