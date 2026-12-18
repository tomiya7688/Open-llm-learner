import unittest

from neo_run_status_label import run_status_label


class RunStatusLabelTest(unittest.TestCase):
    # 正常系: 5 種類の状態がそれぞれの表示名になることを確認する

    def test_maps_each_status_to_label(self):
        self.assertEqual(run_status_label("queued"), "待機")
        self.assertEqual(run_status_label("running"), "実行中")
        self.assertEqual(run_status_label("succeeded"), "成功")
        self.assertEqual(run_status_label("failed"), "失敗")
        self.assertEqual(run_status_label("canceled"), "取消")

    # 拒否系: 対応表に無い文字列と型違いを確認する

    def test_rejects_unknown_status(self):
        with self.assertRaises(ValueError):
            run_status_label("unknown")
        with self.assertRaises(ValueError):
            run_status_label("")
        with self.assertRaises(ValueError):
            run_status_label("RUNNING")

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            run_status_label(None)
        with self.assertRaises(TypeError):
            run_status_label(1)
        with self.assertRaises(TypeError):
            run_status_label(True)


if __name__ == "__main__":
    unittest.main()
