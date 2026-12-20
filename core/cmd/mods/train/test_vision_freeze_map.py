"""vision_freeze_map の試験。5 件のプリセットの対応と、未知の名前・不正な型の拒否を確かめる。"""

import unittest

from vision_freeze import SUPPORTED_MODES, build_freeze_plan
from vision_freeze_map import map_freeze
from vision_presets import vision_preset_names

# 試験で確かめる 5 件の期待値（docs/design/vision-task-heads.md の 8 節 V05 の対応表と一致させる）
_EXPECTED = {
    "写真を種類で分ける（既定）": "linear",
    "複数の種類を付ける": "linear",
    "物の塗り分け（軽い）": "linear",
    "指で指定して切り出す": "linear",
    "決まった種類の塗り分け（高精度）": "lora",
}


# {"責務":{"MapFreezeTest":"既定プリセットの凍結から学習方法への対応を試験するクラス"},
#  "処理":["5 件の対応を期待値と比べる","未知の名前と不正な型を拒否するか確かめる","対応先がすべて vision_freeze の学習方法であることを確かめる"],
#  "補足":"試験どうしは独立して実行できる。"}
class MapFreezeTest(unittest.TestCase):

    # {"責務":{"test_five_presets_map_to_expected_mode":"5 件の対応が期待する学習方法と一致するか確かめる"},
    #  "処理":["表の 5 件の名前を順に map_freeze へ渡す","返り値を期待値と比べる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"一致しない時は試験が失敗する"}
    def test_five_presets_map_to_expected_mode(self):
        # 表の 5 件がすべて対応表に含まれ、期待どおりの学習方法になること
        self.assertEqual(sorted(_EXPECTED), sorted(vision_preset_names()))
        for name, expected in _EXPECTED.items():
            with self.subTest(name=name):
                self.assertEqual(map_freeze(name), expected)

    # {"責務":{"test_mapped_modes_are_supported_by_vision_freeze":"対応先がすべて vision_freeze の学習方法であり、凍結範囲を取れることを確かめる"},
    #  "処理":["5 件の対応先が SUPPORTED_MODES に含まれるか確かめる","build_freeze_plan で凍結範囲を取る"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"対応先が未知の学習方法なら試験が失敗する"}
    def test_mapped_modes_are_supported_by_vision_freeze(self):
        # 対応先はどれも vision_freeze が受け付ける学習方法であること
        for name in _EXPECTED:
            with self.subTest(name=name):
                mode = map_freeze(name)
                self.assertIn(mode, SUPPORTED_MODES)
                self.assertIn("encoder_frozen", build_freeze_plan(mode))

    # {"責務":{"test_unknown_name_raises_value_error":"未知の名前と不正な型が ValueError になるか確かめる"},
    #  "処理":["表にない名前（空白・表記の違い）を渡す","文字列でない値（None・数値）を渡す"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"拒否されない時は試験が失敗する"}
    def test_unknown_name_raises_value_error(self):
        # 表にない名前は完全一致でないため拒否する
        for bad in ["存在しない名前", "写真を種類で分ける", "写真を種類で分ける（既定） ", "all", None, 3]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    map_freeze(bad)

    # {"責務":{"test_all_freeze_maps_to_linear":"SAM 2 の凍結 all が linear（エンコーダ凍結・ヘッドのみ学習）に当たることを確かめる"},
    #  "処理":["指で指定して切り出す の対応を取る","linear の凍結範囲がエンコーダ凍結・ヘッドのみであることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"対応が変わった時は試験が失敗し、設計書 8 節の決定を更新するよう促す"}
    def test_all_freeze_maps_to_linear(self):
        # SAM 2 は既定の線形と同じ軽さで扱う（full や lora には寄せない）
        self.assertEqual(map_freeze("指で指定して切り出す"), "linear")
        plan = build_freeze_plan(map_freeze("指で指定して切り出す"))
        self.assertTrue(plan["encoder_frozen"])
        self.assertEqual(plan["trainable"], ("head",))


if __name__ == "__main__":
    unittest.main()
