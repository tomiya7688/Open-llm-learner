# 判断: 純粋関数。副作用なし。
import unittest

from neo_speed_mode_threads_check import neo_speed_mode_threads_check


class TestNeoSpeedModeThreadsCheck(unittest.TestCase):
    # 正常系: 三つの設定と通常のコア数で ok になる

    def test_normal_cases_are_ok(self):
        for mode in ("eco", "balanced", "fast"):
            for cores in (1, 2, 7, 16):
                self.assertEqual(
                    neo_speed_mode_threads_check(mode, cores),
                    {"ok": True, "problems": []},
                    msg=f"{mode} {cores}",
                )

    # 範囲境界: コア数 1 は有効、0 と負は ValueError、未知の設定は ValueError

    def test_boundary_one_core_is_ok(self):
        self.assertTrue(neo_speed_mode_threads_check("fast", 1)["ok"])

    def test_cores_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_speed_mode_threads_check("eco", 0)
        with self.assertRaises(ValueError):
            neo_speed_mode_threads_check("eco", -3)

    def test_unknown_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_speed_mode_threads_check("slow", 4)

    # 型エラー: 設定が文字列でない、コア数が int でない（bool を含む）は TypeError

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_speed_mode_threads_check(None, 4)
        with self.assertRaises(TypeError):
            neo_speed_mode_threads_check("eco", 2.0)
        with self.assertRaises(TypeError):
            neo_speed_mode_threads_check("eco", "4")

    def test_bool_cores_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_speed_mode_threads_check("eco", True)


if __name__ == "__main__":
    unittest.main()
