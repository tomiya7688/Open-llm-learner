import unittest

from neo_evict_order_check import neo_evict_order_check


class EvictOrderCheckTest(unittest.TestCase):
    # 正常系: 重複が無く空でない順番は ok になる

    def test_accepts_unique_nonempty_order(self):
        self.assertEqual(
            neo_evict_order_check(["a", "b"]), {"ok": True, "problems": []}
        )

    # 範囲境界: 空の順番と重複を問題として返す

    def test_rejects_empty_order(self):
        result = neo_evict_order_check([])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["退避の順番が空"])

    def test_reports_duplicates(self):
        result = neo_evict_order_check(["a", "b", "a", "a"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["退避の順番に重複がある: a"])

    # 型エラー: list 以外と、要素が str でない場合を拒否する

    def test_rejects_wrong_container_and_items(self):
        with self.assertRaises(TypeError):
            neo_evict_order_check("ab")
        with self.assertRaises(TypeError):
            neo_evict_order_check(("a", "b"))
        with self.assertRaises(TypeError):
            neo_evict_order_check(["a", 1])


if __name__ == "__main__":
    unittest.main()
