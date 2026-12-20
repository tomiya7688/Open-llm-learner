# vision_presets の試験。5 件の既定プリセット、未知の名前の拒否、上級者の上書きで凍結の欄だけ変わることを確かめる。
# {"責務":{"module":"vision_presets の既定プリセット変換を試験する"},
#  "処理":["5 件すべての名前が辞書を返すことを確かめる","未知の名前と不正な型が ValueError になることを確かめる","上書きで凍結の欄だけ変わることを確かめる"],
#  "補足":"外部への通信や学習の起動は行わない。"}

import unittest

from vision_presets import vision_preset, vision_preset_names

# 試験で確かめる表の 5 件（docs/design/vision-task-heads.md の 5 の表と一致させる）
_EXPECTED_NAMES = [
    "写真を種類で分ける（既定）",
    "複数の種類を付ける",
    "物の塗り分け（軽い）",
    "指で指定して切り出す",
    "決まった種類の塗り分け（高精度）",
]


# {"責務":{"VisionPresetTest":"既定プリセットの変換を試験するクラス"},
#  "処理":["名前一覧が 5 件で表の順序のとおりか確かめる","各プリセットが task・head・freeze を持つか確かめる","未知の名前、上書きの欄を確かめる"],
#  "補足":"試験ごとに独立して実行できるよう、表の複製だけを比べる。"}
class VisionPresetTest(unittest.TestCase):

    # {"責務":{"test_names_are_five_in_table_order":"既知の名前が表の 5 件を順に返すか確かめる"},
    #  "処理":["一覧を取得する","期待する 5 件と順序まで比べる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"一致しない時は試験が失敗する"}
    def test_names_are_five_in_table_order(self):
        # 名前一覧は表の順序どおり 5 件であること
        self.assertEqual(vision_preset_names(), _EXPECTED_NAMES)

    # {"責務":{"test_all_five_presets_return_config":"5 件すべての名前が task・head・freeze の辞書を返すか確かめる"},
    #  "処理":["各名前で変換する","3 欄がそろっているか確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"欄が足りない時は試験が失敗する"}
    def test_all_five_presets_return_config(self):
        # 5 件すべてが通り、3 欄を持つこと
        for name in _EXPECTED_NAMES:
            with self.subTest(name=name):
                config = vision_preset(name)
                self.assertEqual(set(config.keys()), {"task", "head", "freeze"})

    # {"責務":{"test_known_values":"表の代表的な値（分類の既定、SAM 2 の凍結など）を確かめる"},
    #  "処理":["既定プリセットの値を比べる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"値が違う時は試験が失敗する"}
    def test_known_values(self):
        # 既定の分類は線形（softmax）で、凍結は線形の試験
        self.assertEqual(
            vision_preset("写真を種類で分ける（既定）"),
            {"task": "classification", "head": "linear_softmax", "freeze": "linear_probe"},
        )
        # SAM 2 は凍結（指定だけ使う）
        self.assertEqual(vision_preset("指で指定して切り出す")["freeze"], "all")
        # Mask2Former は LoRA
        self.assertEqual(vision_preset("決まった種類の塗り分け（高精度）")["freeze"], "lora")

    # {"責務":{"test_unknown_name_raises_value_error":"未知の名前と文字列でない値が ValueError になるか確かめる"},
    #  "処理":["未知の名前で呼ぶ","空文字、None、数値で呼ぶ"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"ValueError にならない時は試験が失敗する"}
    def test_unknown_name_raises_value_error(self):
        # 未知の名前は推測せず拒否すること
        with self.assertRaises(ValueError):
            vision_preset("存在しない名前")
        with self.assertRaises(ValueError):
            vision_preset("")
        # 文字列でない値も拒否すること
        with self.assertRaises(ValueError):
            vision_preset(None)
        with self.assertRaises(ValueError):
            vision_preset(1)

    # {"責務":{"test_override_changes_only_freeze":"上級者の上書きで凍結の欄だけ変わるか確かめる"},
    #  "処理":["凍結だけを上書きして変換する","上書きなしの値と比べ、凍結以外が同じか確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"凍結以外が変わる時や凍結が変わらない時は試験が失敗する"}
    def test_override_changes_only_freeze(self):
        base = vision_preset("物の塗り分け（軽い）")
        changed = vision_preset("物の塗り分け（軽い）", {"freeze": "lora"})
        # 凍結の欄だけ変わること
        self.assertEqual(changed["freeze"], "lora")
        self.assertEqual(changed["task"], base["task"])
        self.assertEqual(changed["head"], base["head"])
        # 上書きの後も表の既定値は変わらないこと
        self.assertEqual(vision_preset("物の塗り分け（軽い）")["freeze"], "linear_probe")

    # {"責務":{"test_override_rejects_unknown_key":"上書きできない欄が ValueError になるか確かめる"},
    #  "処理":["表にない欄で上書きする"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"ValueError にならない時は試験が失敗する"}
    def test_override_rejects_unknown_key(self):
        # 表にない欄は黙って捨てず拒否すること
        with self.assertRaises(ValueError):
            vision_preset("複数の種類を付ける", {"loss": "bce"})

    # {"責務":{"test_returned_config_is_a_copy":"返した辞書を変えても表が変わらないか確かめる"},
    #  "処理":["返した辞書を書き換える","同じ名前で取り直して元の値か確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":"表が変わった時は試験が失敗する"}
    def test_returned_config_is_a_copy(self):
        # 返した辞書を書き換えても、次の呼び出しには影響しないこと
        config = vision_preset("複数の種類を付ける")
        config["head"] = "changed"
        self.assertEqual(vision_preset("複数の種類を付ける")["head"], "linear_sigmoid")


if __name__ == "__main__":
    unittest.main()
