# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_mode_yield_check import neo_chat_mode_yield_check


class TestNeoChatModeYieldCheck(unittest.TestCase):
    # 正常系: 学習が要求中でなければ、どの方式も ok になる
    def test_normal(self):
        for mode in ("light", "balanced", "full"):
            self.assertEqual(neo_chat_mode_yield_check(mode, False), {"ok": True, "problems": []})

    # 境界: 学習が要求中で full の時だけ「学習と争う」になる
    def test_boundary(self):
        self.assertEqual(neo_chat_mode_yield_check("full", True), {"ok": False, "problems": ["学習と争う"]})
        self.assertTrue(neo_chat_mode_yield_check("balanced", True)["ok"])
        self.assertTrue(neo_chat_mode_yield_check("light", True)["ok"])

    # 型エラー: training_requested が bool 以外なら TypeError（1 や 0 も含む）
    def test_type_error(self):
        for bad in (1, 0, "True", None):
            with self.assertRaises(TypeError):
                neo_chat_mode_yield_check("full", bad)
        with self.assertRaises(TypeError):
            neo_chat_mode_yield_check(1, True)
        with self.assertRaises(ValueError):
            neo_chat_mode_yield_check("turbo", True)


if __name__ == "__main__":
    unittest.main()
