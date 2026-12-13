# 利用者類型の閾値の境界（U932）の試験。VRAM 12 GB・RAM 8 GB と 4 GB・ストレージ 50 GB の区切りを、ちょうどの値と 1 バイト手前で固定する。
# {"責務":{"module":"user_profile.select_type の資源の規則（A・B・C）の境界値を固定する試験"},
#  "処理":["VRAM 12 GB ちょうど・1 バイト手前で A と B を分ける","VRAM 0・RAM 8 GB 付近で B になる（設計の規則 2 と 3）","VRAM 0・RAM 4 GB 未満・ストレージ 50 GB ちょうどで C、1 バイト手前と 49 GB で C にしない","ストレージが読めない（None）時は C にしない"],
#  "副作用":{"ファイル":"なし（機器の値は引数で渡す）"}}
import unittest

import user_profile as prof

GB = 2**30


def mk(vram_bytes, ram_bytes, cores=8):
    # {"責務":{"mk":"バイト単位の機器情報を作る試験用の補助（境界の 1 バイト手前を表すため、GB 単位の補助は使わない）"},"引数":{"vram_bytes":"VRAM（バイト）","ram_bytes":"RAM（バイト）","cores":"コア数"},"戻り値":{"hw":"detect の形の辞書"}}
    return {"vram_bytes": vram_bytes, "ram_bytes": ram_bytes, "cores": cores}


class ThresholdBoundaryTest(unittest.TestCase):
    # {"責務":{"test_vram_12gb_boundary":"VRAM 12 GB ちょうどは A、1 バイト手前は A にならない（設計の規則 1）"}}
    def test_vram_12gb_boundary(self):
        self.assertEqual(prof.select_type(mk(12 * GB, 16 * GB), 0)["type"], "A")
        self.assertEqual(prof.select_type(mk(12 * GB, 16 * GB), 0)["resource_type"], "A")
        below = prof.select_type(mk(12 * GB - 1, 16 * GB), 0)
        self.assertNotEqual(below["type"], "A")
        self.assertEqual(below["type"], "B")

    # {"責務":{"test_ram_8gb_boundary_with_no_vram":"VRAM 0 で RAM 8 GB ちょうど・1 バイト手前は、どちらも B（規則 2 と 3）。C にはならない"}}
    def test_ram_8gb_boundary_with_no_vram(self):
        at = prof.select_type(mk(0, 8 * GB), 100 * GB)
        self.assertEqual(at["type"], "B")
        self.assertEqual(at["resource_type"], "B")
        below = prof.select_type(mk(0, 8 * GB - 1), 100 * GB)
        self.assertEqual(below["type"], "B")
        self.assertNotEqual(prof.select_type(mk(0, 8 * GB - 1), 0)["type"], "C")

    # {"責務":{"test_ram_4gb_and_storage_50gb_boundary":"VRAM 0・RAM 4 GB 未満・ストレージ 50 GB ちょうどで C。RAM 4 GB ちょうど・ストレージ 1 バイト手前・49 GB では C にしない"}}
    def test_ram_4gb_and_storage_50gb_boundary(self):
        self.assertEqual(prof.select_type(mk(0, 4 * GB - 1), 50 * GB)["type"], "C")
        self.assertEqual(prof.select_type(mk(0, 4 * GB - 1), 50 * GB)["resource_type"], "C")
        self.assertEqual(prof.select_type(mk(0, 4 * GB), 50 * GB)["type"], "B")  # RAM 4 GB ちょうどは C にしない
        self.assertEqual(prof.select_type(mk(0, 4 * GB - 1), 50 * GB - 1)["type"], "B")
        self.assertEqual(prof.select_type(mk(0, 4 * GB - 1), 49 * GB)["type"], "B")

    # {"責務":{"test_storage_none_is_not_c":"ストレージが読めない（None）時は、RAM が少なくても C にしない（安全側で B）"}}
    def test_storage_none_is_not_c(self):
        self.assertEqual(prof.select_type(mk(0, 2 * GB), None)["type"], "B")
        self.assertEqual(prof.select_type(mk(0, 2 * GB), None)["resource_type"], "B")


if __name__ == "__main__":
    unittest.main()
