# 判断: 純粋関数。副作用なし。
import unittest

from neo_idle_yield_check import neo_idle_yield_check


class TestNeoIdleYieldCheck(unittest.TestCase):
    # 正常系: 要求がなければ譲る・譲らないに関係なく ok
    def test_正常系_要求なしは常にok(self):
        self.assertEqual(neo_idle_yield_check(False, True), {"ok": True, "problems": []})
        self.assertEqual(neo_idle_yield_check(False, False), {"ok": True, "problems": []})

    # 正常系: 要求中でも譲るなら ok
    def test_正常系_要求中で譲るならok(self):
        self.assertEqual(neo_idle_yield_check(True, True), {"ok": True, "problems": []})

    # 境界: 要求中で譲らない時だけ問題を1件返す
    def test_境界_要求中で譲らないと問題(self):
        result = neo_idle_yield_check(True, False)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["他の作業と資源を争う"])

    # 型エラー: bool 以外（int の 1 や 0 を含む）は TypeError
    def test_型エラー(self):
        for a, b in [(1, True), (True, 0), (None, False), ("yes", True), (True, None)]:
            with self.subTest(a=a, b=b):
                with self.assertRaises(TypeError):
                    neo_idle_yield_check(a, b)


if __name__ == "__main__":
    unittest.main()
