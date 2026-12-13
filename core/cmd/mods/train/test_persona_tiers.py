# 人物像の資源区分と既定の試験（U1314）。人物像 P001〜P100 の RAM・VRAM を select_type に通し、期待の区分と一致するかを確かめる。
# {"責務":{"test_persona_tiers":"人物像 100 件の資源を select_type（区分の判定）に通し、期待の区分（表から決めた値）と比べる"},
#  "処理":["期待の表（P001〜P100、RAM・VRAM・期待の区分）を持つ","除外の表（理由つき、最大 5 件）を持つ","除外以外の件を select_type に通し、区分が期待と一致することを確かめる","表が 100 件あり、除外が 5 件以下であることを確かめる"],
#  "引数":{},"戻り値":"なし","副作用":{}}
# 期待の区分の決め方（表の文字どおり、user_profile.select_type の規則に従う）:
#  - VRAM が 12GB 以上なら A（VRAM_A_GB）
#  - それ以外で RAM が 8GB 以上なら B（RAM_LOW_GB・規則 2）
#  - RAM が 8GB 未満なら B（規則 3・安全側）。表の 100 件にはこの場合が無い
#  - C は RAM が 4GB 未満の時だけなので、表の 100 件では現れない
# 表の VRAM の読み方: 「VRAM 無し」は 0GB。「社内 PC RAM 16GB」のように GPU が書かれていない件も 0GB とする（区分は B で、VRAM の 0 と 12 未満は同じ結果）。
# 「GPU N 枚」と書かれて VRAM の容量が無い件は、A と B のどちらにもなり得るため除外する。
# ストレージの空きは人物像の表に列が無い。C の判定は RAM が 4GB 未満の時だけ使うので、表の 100 件では結果に影響しない。試験は固定の値を渡す。
import unittest

import user_profile

GB = 2**30
STORAGE_FREE_GB = 100  # 表に列が無い値。C の判定に届かない十分な空きとして固定する（表の件の結果には影響しない）

# 人物像の表（P001〜P100）から作った期待の表。(番号, RAM GB, VRAM GB（None は書かれていない）, 期待の区分)
PERSONAS = [
    ("P001", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P002", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P003", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P004", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P005", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P006", 16, 6, "B"),  # RAM 16GB・VRAM 6GB
    ("P007", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P008", 16, 8, "B"),  # RAM 16GB・VRAM 8GB
    ("P009", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P010", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P011", 32, 12, "A"),  # RAM 32GB・VRAM 12GB
    ("P012", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P013", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P014", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P015", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P016", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P017", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P018", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P019", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P020", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P021", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P022", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P023", 16, 8, "B"),  # RAM 16GB・VRAM 8GB
    ("P024", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P025", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P026", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P027", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P028", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P029", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P030", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P031", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P032", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P033", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P034", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P035", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P036", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P037", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P038", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P039", 32, 8, "B"),  # RAM 32GB・VRAM 8GB
    ("P040", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P041", 32, 8, "B"),  # RAM 32GB・VRAM 8GB
    ("P042", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P043", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P044", 16, 4, "B"),  # RAM 16GB・VRAM 4GB
    ("P045", 64, 24, "A"),  # RAM 64GB・VRAM 24GB
    ("P046", 32, 0, "B"),  # RAM 32GB・VRAM 無し
    ("P047", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P048", 32, 12, "A"),  # RAM 32GB・VRAM 12GB
    ("P049", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P050", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P051", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P052", 32, 0, "B"),  # RAM 32GB・VRAM 無し
    ("P053", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P054", 16, 8, "B"),  # RAM 16GB・VRAM 8GB
    ("P055", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P056", 32, 0, "B"),  # RAM 32GB・VRAM 無し
    ("P057", 64, 16, "A"),  # RAM 64GB・VRAM 16GB
    ("P058", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P059", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P060", 32, 0, "B"),  # RAM 32GB・VRAM 無し
    ("P061", 16, 8, "B"),  # RAM 16GB・VRAM 8GB
    ("P062", 32, 0, "B"),  # RAM 32GB・VRAM 無し
    ("P063", 32, 0, "B"),  # RAM 32GB・VRAM 無し
    ("P064", 16, 8, "B"),  # RAM 16GB・VRAM 8GB
    ("P065", 32, 0, "B"),  # RAM 32GB・VRAM 無し
    ("P066", 32, 0, "B"),  # RAM 32GB・VRAM 無し
    ("P067", 32, 12, "A"),  # RAM 32GB・VRAM 12GB
    ("P068", 16, 0, "B"),  # RAM 16GB・VRAM 無し
    ("P069", 32, 0, "B"),  # RAM 32GB・VRAM 無し
    ("P070", 8, 0, "B"),  # RAM 8GB・VRAM 無し
    ("P071", 128, None, None),  # サーバー RAM 128GB・GPU 2 枚
    ("P072", 16, 0, "B"),  # 社内 PC RAM 16GB
    ("P073", 16, 0, "B"),  # 社内 PC RAM 16GB
    ("P074", 8, 0, "B"),  # 社内 PC RAM 8GB
    ("P075", 16, 0, "B"),  # 社内 PC RAM 16GB
    ("P076", 16, 0, "B"),  # 社内 PC RAM 16GB
    ("P077", 64, None, None),  # 社内サーバー RAM 64GB・GPU 1 枚
    ("P078", 8, 0, "B"),  # 現場 PC RAM 8GB
    ("P079", 16, 0, "B"),  # 社内 PC RAM 16GB
    ("P080", 16, 0, "B"),  # 社内 PC RAM 16GB
    ("P081", 128, None, None),  # 社内サーバー RAM 128GB・GPU 4 枚
    ("P082", 64, 0, "B"),  # 社内サーバー RAM 64GB
    ("P083", 8, 0, "B"),  # 院内 PC RAM 8GB
    ("P084", 8, 0, "B"),  # 事務 PC RAM 8GB
    ("P085", 16, 0, "B"),  # 社内 PC RAM 16GB
    ("P086", 64, 24, "A"),  # RAM 64GB・VRAM 24GB
    ("P087", 64, 24, "A"),  # RAM 64GB・VRAM 24GB
    ("P088", 128, 24, "A"),  # RAM 128GB・VRAM 24GB
    ("P089", 128, 48, "A"),  # RAM 128GB・VRAM 48GB
    ("P090", 64, 24, "A"),  # RAM 64GB・VRAM 24GB
    ("P091", 64, 24, "A"),  # RAM 64GB・VRAM 24GB
    ("P092", 64, 16, "A"),  # RAM 64GB・VRAM 16GB
    ("P093", 128, 24, "A"),  # RAM 128GB・VRAM 24GB
    ("P094", 64, 16, "A"),  # RAM 64GB・VRAM 16GB
    ("P095", 64, 24, "A"),  # RAM 64GB・VRAM 24GB
    ("P096", 128, 24, "A"),  # RAM 128GB・VRAM 24GB
    ("P097", 64, 24, "A"),  # RAM 64GB・VRAM 24GB
    ("P098", 64, 24, "A"),  # RAM 64GB・VRAM 24GB
    ("P099", 256, None, None),  # サーバー RAM 256GB・GPU 8 枚
    ("P100", 32, 8, "B"),  # RAM 32GB・VRAM 8GB
]

# 除外した件と理由（最大 5 件）
EXCLUDED = {
    "P071": "表はサーバーの GPU の枚数（2 枚）だけで、VRAM の容量が書かれていない。VRAM の有無で区分が A と B に分かれるため、判定できない",
    "P077": "表は GPU の枚数（1 枚）だけで、VRAM の容量が書かれていない。区分が A と B に分かれ得るため除外",
    "P081": "表は GPU の枚数（4 枚）だけで、VRAM の容量が書かれていない。区分が A と B に分かれ得るため除外",
    "P099": "表は GPU の枚数（8 枚）だけで、VRAM の容量が書かれていない。区分が A と B に分かれ得るため除外",
}


# {"責務":{"PersonaTiersTest":"人物像の資源の区分の試験"},"引数":{},"戻り値":{},"副作用":{}}
class PersonaTiersTest(unittest.TestCase):
    # {"責務":{"test_table_has_100_personas":"期待の表が P001〜P100 の 100 件で、番号が重ならないことを確かめる"},"引数":{},"戻り値":"なし","副作用":{}}
    def test_table_has_100_personas(self):
        ids = [p[0] for p in PERSONAS]
        self.assertEqual(len(PERSONAS), 100)
        self.assertEqual(ids, [f"P{i:03d}" for i in range(1, 101)])

    # {"責務":{"test_exclusions_are_limited_and_explained":"除外が 5 件以下で、どの件も理由が書かれていることを確かめる"},"引数":{},"戻り値":"なし","副作用":{}}
    def test_exclusions_are_limited_and_explained(self):
        self.assertLessEqual(len(EXCLUDED), 5)
        for pid, reason in EXCLUDED.items():
            self.assertTrue(reason.strip(), pid)
            row = [p for p in PERSONAS if p[0] == pid][0]
            self.assertIsNone(row[2], pid)  # 除外は VRAM の容量が書かれていない件に限る

    # {"責務":{"test_each_persona_matches_expected_tier":"除外以外の 100 件それぞれについて、select_type の区分が期待と一致することを確かめる"},"引数":{},"戻り値":"なし","副作用":{}}
    def test_each_persona_matches_expected_tier(self):
        for pid, ram, vram, expected in PERSONAS:
            if pid in EXCLUDED:
                continue
            with self.subTest(persona=pid):
                hw = {"ram_bytes": ram * GB, "vram_bytes": (vram or 0) * GB, "cores": None}
                got = user_profile.select_type(hw, STORAGE_FREE_GB * GB, "none", False)
                self.assertEqual(got["type"], expected,
                                 f"{pid}: RAM {ram}GB・VRAM {vram}GB の期待は {expected}、実際は {got['type']}（理由: {got['reason']}）")


if __name__ == "__main__":
    unittest.main()
