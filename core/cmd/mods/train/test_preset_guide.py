#!/usr/bin/env python3
# 用途に応じた既定の設定の案内（preset_guide.suggest_preset）の試験。区分と用途の対応、既定への戻り、実在する id だけを返すこと、拒否条件を確かめる。
# {"責務":{"PresetGuideTest":"提案が presets.py の実在する id を返すこと、区分と用途に合うこと、不正な入力を ValueError にすることを確かめる"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preset_guide  # noqa: E402
import presets  # noqa: E402

# presets.py にある id の集合（試験の照合に使う）
PRESET_IDS = {p["id"] for p in presets.PRESETS}


class PresetGuideTest(unittest.TestCase):
    # {"責務":{"test_translate_by_resource":"翻訳の用途で、区分に応じた翻訳の項目を選ぶことを確かめる"}}
    def test_translate_by_resource(self):
        self.assertEqual(preset_guide.suggest_preset("小", "翻訳")["preset"], "translate-fast")
        self.assertEqual(preset_guide.suggest_preset("中", "翻訳")["preset"], "translate")
        self.assertEqual(preset_guide.suggest_preset("大", "翻訳")["preset"], "translate-careful")

    # {"責務":{"test_reason_is_one_sentence":"理由が日本語の一文（句点で終わる）で返ることを確かめる"}}
    def test_reason_is_one_sentence(self):
        result = preset_guide.suggest_preset("中", "文章の校正をしたい")
        self.assertEqual(result["preset"], "proofread")
        self.assertTrue(result["reason"].endswith("。"))
        self.assertEqual(result["reason"].count("。"), 1)

    # {"責務":{"test_returned_ids_exist":"すべての区分と代表的な用途で、返る id が presets.py に実在することを確かめる"}}
    def test_returned_ids_exist(self):
        purposes = ["翻訳", "校正", "補足説明", "検索", "判断", "コード", "ゲーム", "計算", "名前", "雑談", "何か"]
        for resource in preset_guide.RESOURCE_LEVELS:
            for purpose in purposes:
                preset = preset_guide.suggest_preset(resource, purpose)["preset"]
                self.assertIn(preset, PRESET_IDS)

    # {"責務":{"test_fallback_by_size_when_no_match":"用途に合う項目が無いとき、区分の大きさの既定を返すことを確かめる"}}
    def test_fallback_by_size_when_no_match(self):
        self.assertEqual(preset_guide.suggest_preset("小", "宇宙の話")["preset"], "size-small")
        self.assertEqual(preset_guide.suggest_preset("中", "宇宙の話")["preset"], "size-medium")
        self.assertEqual(preset_guide.suggest_preset("大", "宇宙の話")["preset"], "size-large")

    # {"責務":{"test_boundary_resource_levels":"区分の境界（小と大）が、それぞれ小さい既定と大きい既定になることを確かめる"}}
    def test_boundary_resource_levels(self):
        small = preset_guide.suggest_preset("小", "判断")["preset"]
        large = preset_guide.suggest_preset("大", "判断")["preset"]
        self.assertEqual(small, "judgment-fast")
        self.assertEqual(large, "judgment-careful")

    # {"責務":{"test_rejects_unknown_resource":"区分が 小・中・大 以外のとき ValueError になることを確かめる"}}
    def test_rejects_unknown_resource(self):
        for bad in ("", "small", "極小", "大中", None, 1):
            with self.assertRaises(ValueError):
                preset_guide.suggest_preset(bad, "翻訳")

    # {"責務":{"test_rejects_empty_purpose":"用途が空・空白だけ・文字列以外のとき ValueError になることを確かめる"}}
    def test_rejects_empty_purpose(self):
        for bad in ("", "   ", None, 3):
            with self.assertRaises(ValueError):
                preset_guide.suggest_preset("中", bad)


if __name__ == "__main__":
    unittest.main()
