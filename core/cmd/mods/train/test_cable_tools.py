# 電線の太さと許容電流の換算（U2315）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"最小の選択・足りない場合・表の順不同・負とゼロ・空の表・確認の判定を確かめる"},
#  "処理":["choose_cable の最も細い太さの選択を確かめる","choose_cable の足りない場合の ValueError（「足りません」）を確かめる","表の順不同でも結果が変わらないことを確かめる","必要電流の負・ゼロ・数でない値の ValueError を確かめる","表の空・太さ・許容電流の負とゼロの ValueError を確かめる","check_cable の足りる・足りないの判定を確かめる","check_cable の表に無い太さの ValueError を確かめる","display に参照値の確認を促す文言が入ることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import cable_tools as ct

# 試験に使う参照値の表（昇順にしてある。順不同の試験では並べ替えて使う）
_TABLE = [
    {"size_mm2": 1.5, "ampacity": 15},
    {"size_mm2": 2.5, "ampacity": 21},
    {"size_mm2": 4, "ampacity": 28},
    {"size_mm2": 6, "ampacity": 36},
    {"size_mm2": 10, "ampacity": 50},
]


# {"責務":{"CableToolsTest":"cable_tools の太さの選択・確認・検査を確かめる unittest の試験群"}}
class CableToolsTest(unittest.TestCase):

    # {"責務":{"test_choose_smallest_sufficient":"必要電流に足りる最も細い太さが選ばれることを確かめる"}}
    def test_choose_smallest_sufficient(self):
        r = ct.choose_cable(20, _TABLE)
        # 20 A は 1.5 mm²（15 A）では足りず、2.5 mm²（21 A）が最も細い
        self.assertEqual(r["size_mm2"], 2.5)
        self.assertEqual(r["ampacity"], 21)
        self.assertIn("2.5 mm²", r["display"])

    # {"責務":{"test_choose_exact_match":"許容電流がちょうど必要電流に等しい行が選ばれることを確かめる"}}
    def test_choose_exact_match(self):
        r = ct.choose_cable(28, _TABLE)
        # 必要電流と同じ許容電流は足りるので 4 mm² が選ばれる
        self.assertEqual(r["size_mm2"], 4)

    # {"責務":{"test_choose_raises_when_insufficient":"どの太さも足りない時に ValueError と「足りません」が出ることを確かめる"}}
    def test_choose_raises_when_insufficient(self):
        with self.assertRaises(ValueError) as cm:
            ct.choose_cable(60, _TABLE)
        self.assertIn("足りません", str(cm.exception))

    # {"責務":{"test_choose_order_independent":"表の並びが順不同でも同じ太さが選ばれることを確かめる"}}
    def test_choose_order_independent(self):
        shuffled = [_TABLE[3], _TABLE[0], _TABLE[4], _TABLE[2], _TABLE[1]]
        self.assertEqual(ct.choose_cable(20, shuffled)["size_mm2"], 2.5)
        # 元の表は並べ直されずに残る
        self.assertEqual(shuffled[0]["size_mm2"], 6)

    # {"責務":{"test_choose_rejects_non_positive_amps":"必要電流が 0 以下や数でない時に ValueError になることを確かめる"}}
    def test_choose_rejects_non_positive_amps(self):
        for bad in [0, -5, True, "abc", float("nan")]:
            with self.assertRaises(ValueError, msg=repr(bad)):
                ct.choose_cable(bad, _TABLE)

    # {"責務":{"test_choose_rejects_empty_table":"表が空の時に ValueError になることを確かめる"}}
    def test_choose_rejects_empty_table(self):
        with self.assertRaises(ValueError):
            ct.choose_cable(10, [])

    # {"責務":{"test_table_rejects_non_positive_values":"太さ・許容電流が負やゼロの行で ValueError になることを確かめる"}}
    def test_table_rejects_non_positive_values(self):
        bad_tables = [
            [{"size_mm2": 0, "ampacity": 10}],
            [{"size_mm2": 2.5, "ampacity": -1}],
            [{"size_mm2": -1, "ampacity": 10}],
            [{"size_mm2": 2.5, "ampacity": 0}],
        ]
        for table in bad_tables:
            with self.assertRaises(ValueError, msg=repr(table)):
                ct.choose_cable(5, table)

    # {"責務":{"test_check_cable_ok_and_ng":"指定した太さで足りる・足りないの判定を確かめる"}}
    def test_check_cable_ok_and_ng(self):
        ok = ct.check_cable(4, 28, _TABLE)
        self.assertTrue(ok["ok"])
        self.assertEqual(ok["ampacity"], 28)
        ng = ct.check_cable(1.5, 20, _TABLE)
        self.assertFalse(ng["ok"])
        self.assertEqual(ng["ampacity"], 15)
        self.assertIn("足りません", ng["display"])

    # {"責務":{"test_check_cable_unknown_size":"表に無い太さで ValueError になることを確かめる"}}
    def test_check_cable_unknown_size(self):
        with self.assertRaises(ValueError):
            ct.check_cable(3, 10, _TABLE)

    # {"責務":{"test_display_contains_confirm_text":"両関数の表示文に参照値の確認を促す文言が入ることを確かめる"}}
    def test_display_contains_confirm_text(self):
        r = ct.choose_cable(10, _TABLE)
        self.assertIn("必ず規格の表で確認してください", r["display"])
        c = ct.check_cable(10, 10, _TABLE)
        self.assertIn("必ず規格の表で確認してください", c["display"])


if __name__ == "__main__":
    unittest.main()
