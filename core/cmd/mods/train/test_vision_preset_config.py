# vision_preset_config の試験。5 件の変換、未知の名前の拒否、凍結の値が vision_freeze で検査できることを確かめる。
# {"責務":{"module":"vision_preset_config の既定プリセット変換を試験する"},
#  "処理":["5 件すべての変換結果を表と比べる","未知の名前と不正な型が ValueError になることを確かめる","凍結の値を vision_freeze の学習方法で検査する"],
#  "補足":"外部への通信や学習の起動は行わない。"}

import unittest

from vision_freeze import SUPPORTED_MODES, build_freeze_plan
from vision_preset_config import _FREEZE_TO_MODE, preset_to_config

# 試験で確かめる 5 件の期待値（docs/design/vision-task-heads.md の 5 の表と一致させる）
_EXPECTED = {
    "写真を種類で分ける（既定）": {"arch": "dinov2", "head": "linear_softmax", "freeze": "linear_probe"},
    "複数の種類を付ける": {"arch": "dinov2", "head": "linear_sigmoid", "freeze": "linear_probe"},
    "物の塗り分け（軽い）": {"arch": "dinov2", "head": "light", "freeze": "linear_probe"},
    "指で指定して切り出す": {"arch": "sam2", "head": "sam2", "freeze": "all"},
    "決まった種類の塗り分け（高精度）": {"arch": "mask2former", "head": "mask2former", "freeze": "lora"},
}


# {"責務":{"PresetToConfigTest":"既定プリセットから学習設定への変換を試験するクラス"},
#  "処理":["5 件の変換結果を期待値と比べる","未知の名前と不正な型を拒否するか確かめる","凍結の値を vision_freeze で検査する"],
#  "補足":"試験どうしは独立して実行できる。"}
class PresetToConfigTest(unittest.TestCase):

    # {"責務":{"test_five_presets_convert_to_expected_config":"5 件の変換結果が期待する arch・head・freeze と一致するか確かめる"},
    #  "処理":["各プリセット名で変換する","3 欄の辞書として期待値と比べる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"一致しない時は試験が失敗する"}
    def test_five_presets_convert_to_expected_config(self):
        # 5 件すべてが期待どおりの 3 欄の辞書になること
        self.assertEqual(len(_EXPECTED), 5)
        for name, expected in _EXPECTED.items():
            with self.subTest(name=name):
                self.assertEqual(preset_to_config(name), expected)

    # {"責務":{"test_returns_fresh_dict":"変換結果を書き換えても次の変換に影響しないか確かめる"},
    #  "処理":["1 回目の結果を書き換える","2 回目の結果が元の値のままか確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"表が変わっていれば試験が失敗する"}
    def test_returns_fresh_dict(self):
        # 呼び出しごとに別の辞書になっていること
        name = "指で指定して切り出す"
        first = preset_to_config(name)
        first["head"] = "changed"
        self.assertEqual(preset_to_config(name)["head"], "sam2")

    # {"責務":{"test_unknown_name_raises_value_error":"未知の名前と不正な型が ValueError になるか確かめる"},
    #  "処理":["未知の文字列を渡す","近い名前（空白や表記の違い）も拒否されるか確かめる","文字列でない値を渡す"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"拒否されない時は試験が失敗する"}
    def test_unknown_name_raises_value_error(self):
        # 表にない名前は完全一致でないため拒否する
        for bad in ["存在しない名前", "写真を種類で分ける", "写真を種類で分ける（既定） ", None, 3]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    preset_to_config(bad)

    # {"責務":{"test_freeze_values_checked_by_vision_freeze":"凍結の値のうち対応がある 2 通りが vision_freeze の学習方法として通るか確かめる"},
    #  "処理":["linear_probe と lora を対応表で学習方法に変換する","build_freeze_plan で凍結範囲を取り、期待どおりか確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"凍結の範囲が期待と違う、または対応が無い時は試験が失敗する"}
    def test_freeze_values_checked_by_vision_freeze(self):
        # 線形の試験はエンコーダ凍結でヘッドだけ学習、LoRA は凍結と LoRA 層・ヘッドの学習
        plan = build_freeze_plan(_FREEZE_TO_MODE["linear_probe"])
        self.assertTrue(plan["encoder_frozen"])
        self.assertEqual(plan["trainable"], ("head",))

        plan = build_freeze_plan(_FREEZE_TO_MODE["lora"])
        self.assertTrue(plan["encoder_frozen"])
        self.assertEqual(plan["trainable"], ("lora_adapter", "head"))

        # 対応先はどれも vision_freeze が受け付ける学習方法であること
        for mode in _FREEZE_TO_MODE.values():
            with self.subTest(mode=mode):
                self.assertIn(mode, SUPPORTED_MODES)

    # {"責務":{"test_all_freeze_is_not_mapped":"SAM 2 の凍結（all）は vision_freeze の学習方法に対応しないことを明示する"},
    #  "処理":["対応表に all が無いか確かめる","vision_freeze の学習方法に all に当たる名前が無いか確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"対応が増えた時は試験が失敗し、設計書の残る課題を更新するよう促す"}
    def test_all_freeze_is_not_mapped(self):
        # all は vision_freeze に無いので対応表に入れていないこと（残る課題として設計書に記載）
        self.assertNotIn("all", _FREEZE_TO_MODE)
        self.assertNotIn("all", SUPPORTED_MODES)


if __name__ == "__main__":
    unittest.main()
