# チェックポイント保持の境界（checkpoint_limits.plan_keep・V4117）の試験。件数と容量の上限ちょうどと超過を確かめる。
import unittest

import checkpoint_limits as cl


# {"責務":{"CheckpointPlanBoundaryTest":"件数の上限・容量の上限・両方の超過の境界で、削除候補が正しいことを確かめる"}}
class CheckpointPlanBoundaryTest(unittest.TestCase):
    # {"責務":{"_items":"試験用のチェックポイントの一覧を作る（step は 1 から始まる連番）"},
    #  "処理":["name を c1 から付け、step を 1 から増やし、bytes を全件同じ値にする"],
    #  "引数":{"sizes":"各チェックポイントの bytes の list"},"戻り値":{"items":"[{name, step, bytes}] の list"}}
    def _items(self, sizes):
        return [{"name": f"c{i + 1}", "step": i + 1, "bytes": size} for i, size in enumerate(sizes)]

    # {"責務":{"test_count_equal_to_limit_keeps_all":"件数がちょうど上限の時は、一件も削除しないことを確かめる"},
    #  "処理":["3 件・上限 3 件・容量は十分の時に delete が空か確かめる"],"引数":{},"戻り値":[]}
    def test_count_equal_to_limit_keeps_all(self):
        self.assertEqual(cl.plan_keep(self._items([10, 10, 10]), 3, 1000), [])

    # {"責務":{"test_count_over_limit_deletes_oldest":"件数が上限を一件超えた時、最も古い一件だけが削除されることを確かめる"},
    #  "処理":["4 件・上限 3 件で delete が古い順の c1 だけになるか確かめる"],"引数":{},"戻り値":[]}
    def test_count_over_limit_deletes_oldest(self):
        self.assertEqual(cl.plan_keep(self._items([10, 10, 10, 10]), 3, 1000), ["c1"])

    # {"責務":{"test_bytes_equal_to_limit_keeps_all":"合計容量がちょうど上限の時は、一件も削除しないことを確かめる"},
    #  "処理":["10 バイトの 3 件・容量上限 30 で delete が空か確かめる"],"引数":{},"戻り値":[]}
    def test_bytes_equal_to_limit_keeps_all(self):
        self.assertEqual(cl.plan_keep(self._items([10, 10, 10]), 10, 30), [])

    # {"責務":{"test_bytes_over_limit_deletes_until_fit":"合計容量が上限を超えた時、新しい方から収まる分だけ残ることを確かめる"},
    #  "処理":["10 バイトの 3 件・容量上限 25 で c1 だけが削除候補になるか確かめる"],"引数":{},"戻り値":[]}
    def test_bytes_over_limit_deletes_until_fit(self):
        self.assertEqual(cl.plan_keep(self._items([10, 10, 10]), 10, 25), ["c1"])

    # {"責務":{"test_both_over_limit":"件数と容量の両方が超えた時、どちらか厳しい方で削除されることを確かめる"},
    #  "処理":["4 件・件数上限 2・容量上限 15 で新しい 1 件だけが残り、残りが古い順に返るか確かめる",
    #          "容量だけが厳しい時（件数 10・容量 15）も同じく 1 件だけ残ることを確かめる"],"引数":{},"戻り値":[]}
    def test_both_over_limit(self):
        self.assertEqual(cl.plan_keep(self._items([10, 10, 10, 10]), 2, 15), ["c1", "c2", "c3"])
        self.assertEqual(cl.plan_keep(self._items([10, 10, 10, 10]), 10, 15), ["c1", "c2", "c3"])

    # {"責務":{"test_zero_limits":"上限が 0 の時は、全件が削除候補になることを確かめる"},
    #  "処理":["件数上限 0 と容量上限 0 のそれぞれで、全件が古い順に返るか確かめる"],"引数":{},"戻り値":[]}
    def test_zero_limits(self):
        self.assertEqual(cl.plan_keep(self._items([10, 10]), 0, 1000), ["c1", "c2"])
        self.assertEqual(cl.plan_keep(self._items([10, 10]), 10, 0), ["c1", "c2"])

    # {"責務":{"test_invalid_limits_rejected":"負・bool・int でない上限を ValueError にすることを確かめる"},
    #  "処理":["-1・True・1.5 を件数と容量のそれぞれに渡し、ValueError になるか確かめる"],"引数":{},"戻り値":[]}
    def test_invalid_limits_rejected(self):
        items = self._items([10])
        for bad in (-1, True, 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    cl.plan_keep(items, bad, 1000)
                with self.assertRaises(ValueError):
                    cl.plan_keep(items, 1, bad)


if __name__ == "__main__":
    unittest.main()
