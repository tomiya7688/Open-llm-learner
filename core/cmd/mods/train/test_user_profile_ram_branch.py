# 利用者類型の RAM_LOW_GB（8 GB）の分岐の試験（U960）。類型 B の規則 2（RAM 8 GB 以上）と規則 3（RAM 8 GB 未満・読めない）が、理由の文で区別されることを固定する。
# {"責務":{"module":"user_profile.select_type の規則 2・規則 3 の分岐（RAM_LOW_GB）と、類型の結果が変わらないことを確かめる試験"},
#  "処理":["RAM 8 GB ちょうどは規則 2、1 バイト手前は規則 3 の理由になる","VRAM 8 GB・RAM 8 GB は規則 2 の理由で B になる","RAM が読めない時は規則 3 の理由で B になる（類型は変わらない）"],
#  "副作用":{"ファイル":"なし（機器の値は引数で渡す）"}}
import unittest

import user_profile as prof

GB = 2**30


def mk(vram_bytes, ram_bytes, cores=8):
    # {"責務":{"mk":"バイト単位の機器情報を作る試験用の補助"},"引数":{"vram_bytes":"VRAM（バイト）","ram_bytes":"RAM（バイト）","cores":"コア数"},"戻り値":{"hw":"detect の形の辞書"}}
    return {"vram_bytes": vram_bytes, "ram_bytes": ram_bytes, "cores": cores}


class RamLowBranchTest(unittest.TestCase):
    # {"責務":{"test_ram_8gb_exact_is_rule2":"VRAM 0・RAM 8 GB ちょうどは規則 2 の理由で B。類型の結果は B のまま"}}
    def test_ram_8gb_exact_is_rule2(self):
        r = prof.select_type(mk(0, prof.RAM_LOW_GB * GB), 100 * GB)
        self.assertEqual((r["type"], r["resource_type"]), ("B", "B"))
        self.assertIn("規則 2", r["reason"])
        self.assertNotIn("規則 3", r["reason"])

    # {"責務":{"test_ram_one_byte_below_8gb_is_rule3":"VRAM 0・RAM 8 GB の 1 バイト手前は規則 3 の理由で B（類型は同じ）"}}
    def test_ram_one_byte_below_8gb_is_rule3(self):
        r = prof.select_type(mk(0, prof.RAM_LOW_GB * GB - 1), 100 * GB)
        self.assertEqual((r["type"], r["resource_type"]), ("B", "B"))
        self.assertIn("規則 3", r["reason"])
        self.assertNotIn("規則 2", r["reason"])

    # {"責務":{"test_small_vram_with_8gb_ram_is_rule2":"VRAM 8 GB（12 GB 未満）・RAM 8 GB は規則 2 の理由で B"}}
    def test_small_vram_with_8gb_ram_is_rule2(self):
        r = prof.select_type(mk(8 * GB, prof.RAM_LOW_GB * GB), 0)
        self.assertEqual(r["type"], "B")
        self.assertIn("規則 2", r["reason"])

    # {"責務":{"test_unknown_ram_is_rule3":"RAM が読めない（None）時は規則 3 の理由で B（安全側）"}}
    def test_unknown_ram_is_rule3(self):
        r = prof.select_type(mk(0, None), 100 * GB)
        self.assertEqual((r["type"], r["resource_type"]), ("B", "B"))
        self.assertIn("規則 3", r["reason"])


if __name__ == "__main__":
    unittest.main()
