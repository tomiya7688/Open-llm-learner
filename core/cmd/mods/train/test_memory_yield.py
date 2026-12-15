# 他の作業のための VRAM の退避の判定（memory_yield.py・U3722）の試験。
import unittest

import memory_yield as my


# {"責務":{"MemoryYieldTest":"退避の順番と量、空き量で足りる時、不正な入力の拒否を確かめる"}}
class MemoryYieldTest(unittest.TestCase):
    # {"責務":{"_jobs":"試験で使う作業の一覧を作る"},
    #  "処理":["名前・優先度・VRAM の量を並べた dict の list を返す"],
    #  "引数":{"spec":"(名前, 優先度, VRAM の MB) の tuple の list"},"戻り値":{"jobs":"作業の dict の list"}}
    def _jobs(self, spec):
        return [{"name": n, "priority": p, "vram_mb": v} for n, p, v in spec]

    # {"責務":{"test_free_enough_pauses_nothing":"空き量だけで足りる時に何も退避しないことを確かめる"},
    #  "処理":["必要量 4000 に対し空き 5000 なら空の一覧になるか確かめる"],"引数":{},"戻り値":[]}
    def test_free_enough_pauses_nothing(self):
        jobs = self._jobs([("train", 1, 6000)])
        self.assertEqual(my.plan_yield(jobs, 4000, 5000), [])

    # {"責務":{"test_lowest_priority_first":"優先度の低い作業から順に、必要量に届くまで退避することを確かめる"},
    #  "処理":["優先度 1・2・3 の作業で、必要量を満たす最小の組（1 と 2）が選ばれるか確かめる"],"引数":{},"戻り値":[]}
    def test_lowest_priority_first(self):
        jobs = self._jobs([("high", 3, 4000), ("low", 1, 3000), ("mid", 2, 2000)])
        # 空き 1000 + low 3000 = 4000 で必要量 4000 に届くので mid と high は残す
        self.assertEqual(my.plan_yield(jobs, 4000, 1000), ["low"])
        # 必要量 5500 では low の後に mid も退避する
        self.assertEqual(my.plan_yield(jobs, 5500, 1000), ["low", "mid"])

    # {"責務":{"test_stops_at_needed_amount":"必要量に届いた時点で退避を止めることを確かめる"},
    #  "処理":["必要量に届くまでの作業だけが一覧に入るか確かめる"],"引数":{},"戻り値":[]}
    def test_stops_at_needed_amount(self):
        jobs = self._jobs([("a", 1, 1000), ("b", 2, 1000), ("c", 3, 1000)])
        self.assertEqual(my.plan_yield(jobs, 2000, 0), ["a", "b"])

    # {"責務":{"test_tie_broken_by_name":"同じ優先度では名前順に退避することを確かめる"},
    #  "処理":["優先度 1 の b と a を与え、a が先に選ばれるか確かめる"],"引数":{},"戻り値":[]}
    def test_tie_broken_by_name(self):
        jobs = self._jobs([("b", 1, 1000), ("a", 1, 1000)])
        self.assertEqual(my.plan_yield(jobs, 1000, 0), ["a"])

    # {"責務":{"test_zero_vram_job_skipped":"VRAM を使わない作業は退避の一覧に入らないことを確かめる"},
    #  "処理":["優先度の低い 0 MB の作業が飛ばされ、次の作業が選ばれるか確かめる"],"引数":{},"戻り値":[]}
    def test_zero_vram_job_skipped(self):
        jobs = self._jobs([("idle", 0, 0), ("work", 1, 2000)])
        self.assertEqual(my.plan_yield(jobs, 2000, 0), ["work"])

    # {"責務":{"test_impossible_raises":"全ての作業を退避しても足りない時に ValueError になることを確かめる"},
    #  "処理":["合計 3000 の作業に対し必要量 5000 を要求して ValueError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_impossible_raises(self):
        jobs = self._jobs([("a", 1, 1000), ("b", 2, 2000)])
        with self.assertRaises(ValueError):
            my.plan_yield(jobs, 5000, 0)
        with self.assertRaises(ValueError):
            my.plan_yield([], 1, 0)

    # {"責務":{"test_rejects_negative_sizes":"負の量を拒否することを確かめる"},
    #  "処理":["必要量・空き量・作業の VRAM の各々に負の値を与え ValueError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_rejects_negative_sizes(self):
        jobs = self._jobs([("a", 1, 1000)])
        with self.assertRaises(ValueError):
            my.plan_yield(jobs, -1, 0)
        with self.assertRaises(ValueError):
            my.plan_yield(jobs, 1000, -1)
        with self.assertRaises(ValueError):
            my.plan_yield(self._jobs([("a", 1, -5)]), 1, 0)

    # {"責務":{"test_need_equal_to_free_pauses_nothing":"必要量と空き量が等しい時に何も退避しないことを確かめる"},
    #  "処理":["必要量 4000 と空き 4000 で空の一覧になるか確かめる"],"引数":{},"戻り値":[]}
    def test_need_equal_to_free_pauses_nothing(self):
        jobs = self._jobs([("train", 1, 6000)])
        self.assertEqual(my.plan_yield(jobs, 4000, 4000), [])

    # {"責務":{"test_need_over_total_of_jobs_raises":"必要量が全作業の合計と空き量を超える時に ValueError になることを確かめる"},
    #  "処理":["合計 3000 の作業と空き 1000 で、必要量 4001 は ValueError、必要量 4000 は全作業の退避になるか確かめる"],"引数":{},"戻り値":[]}
    def test_need_over_total_of_jobs_raises(self):
        jobs = self._jobs([("a", 1, 1000), ("b", 2, 2000)])
        # 空き 1000 と全作業 3000 の合計 4000 に届かないので拒否する
        with self.assertRaises(ValueError):
            my.plan_yield(jobs, 4001, 1000)
        # 合計ちょうどの 4000 は全作業の退避で届く
        self.assertEqual(my.plan_yield(jobs, 4000, 1000), ["a", "b"])

    # {"責務":{"test_rejects_duplicate_names":"作業の名前の重複を拒否することを確かめる"},
    #  "処理":["同じ名前の作業を含む一覧で ValueError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_rejects_duplicate_names(self):
        jobs = self._jobs([("a", 1, 1000), ("a", 2, 1000)])
        with self.assertRaises(ValueError):
            my.plan_yield(jobs, 1000, 0)

    # {"責務":{"test_rejects_bad_shapes":"形が違う作業・bool・空の名前を拒否することを確かめる"},
    #  "処理":["dict でない要素、名前が空、優先度が bool、量が bool の各々で ValueError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_rejects_bad_shapes(self):
        with self.assertRaises(ValueError):
            my.plan_yield(["a"], 1, 0)
        with self.assertRaises(ValueError):
            my.plan_yield([{"name": "", "priority": 1, "vram_mb": 1}], 1, 0)
        with self.assertRaises(ValueError):
            my.plan_yield([{"name": "a", "priority": True, "vram_mb": 1}], 1, 0)
        with self.assertRaises(ValueError):
            my.plan_yield([{"name": "a", "priority": 1, "vram_mb": True}], 1, 0)
        with self.assertRaises(ValueError):
            my.plan_yield("not a list", 1, 0)


if __name__ == "__main__":
    unittest.main()
