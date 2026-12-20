#!/usr/bin/env python3
# プリセット推薦の試験: 区分ごとの名前、分類の接尾辞、未知の値と型の拒否。
# {"責務":{"test_preset_recommend":"recommend_preset が区分と目的から正しい名前を返し、不正な入力を拒否することを確かめる"},"処理":["区分ごとの推薦名を確かめる","classify の接尾辞を確かめる","未知の区分・目的で ValueError になることを確かめる","str 以外で TypeError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preset_recommend  # noqa: E402


class TestPresetRecommend(unittest.TestCase):
    # {"責務":{"TestPresetRecommend":"プリセット推薦の試験をまとめる"},"処理":["正常系と異常系の試験を実行する"],"引数":[],"戻り値":[],"副作用":{}}

    def test_区分ごとの推薦名を返す(self):
        # 区分の表どおりの名前が返ることを確かめる（目的は chat で固定）
        self.assertEqual(preset_recommend.recommend_preset("storage_only", "chat"), "ngram")
        self.assertEqual(preset_recommend.recommend_preset("cpu_only", "chat"), "ngram")
        self.assertEqual(preset_recommend.recommend_preset("low_ram", "chat"), "gru")
        self.assertEqual(preset_recommend.recommend_preset("gaming", "chat"), "small_transformer")
        self.assertEqual(preset_recommend.recommend_preset("workstation", "chat"), "transformer")

    def test_目的が翻訳と校正の時も区分の名前を返す(self):
        # translate と proofread は接尾辞を付けず、区分の名前をそのまま返す
        self.assertEqual(preset_recommend.recommend_preset("gaming", "translate"), "small_transformer")
        self.assertEqual(preset_recommend.recommend_preset("low_ram", "proofread"), "gru")

    def test_分類の時は_classifier_を付ける(self):
        # 分類の目的では、表の名前に接尾辞を付けて返す
        self.assertEqual(preset_recommend.recommend_preset("cpu_only", "classify"), "ngram_classifier")
        self.assertEqual(preset_recommend.recommend_preset("workstation", "classify"), "transformer_classifier")

    def test_未知の区分は_ValueError(self):
        # 区分の表に無い値は拒否する
        with self.assertRaises(ValueError):
            preset_recommend.recommend_preset("mobile", "chat")
        # 大文字の区分も未知として拒否する
        with self.assertRaises(ValueError):
            preset_recommend.recommend_preset("GAMING", "chat")

    def test_未知の目的は_ValueError(self):
        # 目的の一覧に無い値は拒否する
        with self.assertRaises(ValueError):
            preset_recommend.recommend_preset("gaming", "summarize")
        # 空文字も未知として拒否する
        with self.assertRaises(ValueError):
            preset_recommend.recommend_preset("gaming", "")

    def test_str_以外は_TypeError(self):
        # 区分が str でない時は型で拒否する
        with self.assertRaises(TypeError):
            preset_recommend.recommend_preset(None, "chat")
        with self.assertRaises(TypeError):
            preset_recommend.recommend_preset(1, "chat")
        # 目的が str でない時も型で拒否する
        with self.assertRaises(TypeError):
            preset_recommend.recommend_preset("gaming", None)
        with self.assertRaises(TypeError):
            preset_recommend.recommend_preset("gaming", b"chat")


if __name__ == "__main__":
    unittest.main()
