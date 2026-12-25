#!/usr/bin/env python3
# preset_recommend_hw の試験。全ての目的・区分・警告・不正入力の拒否を確かめる。ファイル入出力は行わない。
# {"責務":{"TestPresetRecommendHw":"ハードウェア推薦の純粋関数を unittest で確かめる"},"処理":["目的ごとの区分別の推薦を確かめる","警告の条件を確かめる","不正な引数の ValueError を確かめる","推薦表の複写を確かめる"],"引数":{},"戻り値":{},"副作用":{"なし":"入出力を行わない"}}

import math
import unittest

from preset_recommend_hw import GOALS, preset_table, recommend


# {"責務":{"TestPresetRecommendHw":"preset_recommend_hw の振る舞いを試験するテストケースの集まり"},"処理":["各目的の区分別の推薦名を確かめる","警告の有無を確かめる","不正入力の例外を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":["区分の境界は 8 GB と 32 GB"]}
class TestPresetRecommendHw(unittest.TestCase):

    # {"責務":{"test_chat_tiers":"対話の目的で小・中・大の区分を確かめる"},"処理":["小区分・中区分・大区分の入力で推薦名を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_chat_tiers(self):
        self.assertEqual(recommend(4, 0, "chat")["preset"], "chat_small")
        self.assertEqual(recommend(16, 0, "chat")["preset"], "chat_medium")
        self.assertEqual(recommend(64, 0, "chat")["preset"], "chat_large")

    # {"責務":{"test_chat_uses_larger_of_ram_and_vram":"対話の区分は RAM と VRAM の大きい方で決まることを確かめる"},"処理":["VRAM だけ大きい時の区分を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_chat_uses_larger_of_ram_and_vram(self):
        self.assertEqual(recommend(2, 12, "chat")["preset"], "chat_medium")

    # {"責務":{"test_translate_tiers":"翻訳の目的で小と中の区分を確かめる"},"処理":["小区分と中区分の推薦名を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_translate_tiers(self):
        self.assertEqual(recommend(6, 0, "translate")["preset"], "translate_small")
        self.assertEqual(recommend(32, 0, "translate")["preset"], "translate_medium")

    # {"責務":{"test_proofread_tiers":"校正の目的で小と中の区分を確かめる"},"処理":["小区分と中区分の推薦名を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_proofread_tiers(self):
        self.assertEqual(recommend(7.5, 0, "proofread")["preset"], "proofread_small")
        self.assertEqual(recommend(8, 0, "proofread")["preset"], "proofread_medium")

    # {"責務":{"test_search_is_always_index":"検索の目的は区分によらず search_index になることを確かめる"},"処理":["小中大の三つの区分で推薦名を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_search_is_always_index(self):
        for ram in (1, 16, 64):
            self.assertEqual(recommend(ram, 0, "search")["preset"], "search_index")

    # {"責務":{"test_train_small_offload_below_16_vram":"学習でVRAMが16 GB未満ならオフロード版になることを確かめる"},"処理":["VRAM 8 GB と 15.9 GB で推薦名を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_train_small_offload_below_16_vram(self):
        self.assertEqual(recommend(32, 8, "train_small")["preset"], "train_small_offload")
        self.assertEqual(recommend(32, 15.9, "train_small")["preset"], "train_small_offload")

    # {"責務":{"test_train_small_full_at_16_vram":"学習でVRAMが16 GB以上ならば通常版になることを確かめる"},"処理":["VRAM 16 GB と 24 GB で推薦名を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_train_small_full_at_16_vram(self):
        self.assertEqual(recommend(32, 16, "train_small")["preset"], "train_small_full")
        self.assertEqual(recommend(64, 24, "train_small")["preset"], "train_small_full")

    # {"責務":{"test_warning_low_ram":"RAM が 4 GB 未満の時だけ RAM の警告が出ることを確かめる"},"処理":["3.9 GB と 4 GB で警告の有無を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_warning_low_ram(self):
        warned = recommend(3.9, 0, "chat")["warnings"]
        self.assertEqual(warned, ["メモリが 4 GB より少ないため、読み込みが遅くなる可能性があります。"])
        self.assertEqual(recommend(4, 0, "chat")["warnings"], [])

    # {"責務":{"test_warning_train_low_vram":"学習で VRAM が 8 GB 未満の時だけ学習の警告が出ることを確かめる"},"処理":["7.9 GB と 8 GB で警告の有無を比べる","学習以外の目的では出ないことを確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_warning_train_low_vram(self):
        self.assertEqual(recommend(32, 7.9, "train_small")["warnings"],
                         ["GPU メモリが少ないため、学習は時間がかかります。"])
        self.assertEqual(recommend(32, 8, "train_small")["warnings"], [])
        self.assertEqual(recommend(32, 4, "chat")["warnings"], [])

    # {"責務":{"test_both_warnings_order":"RAM 不足と学習の GPU 不足が両方なら RAM の警告が先に並ぶことを確かめる"},"処理":["RAM 2 GB・VRAM 2 GB の学習で警告の順を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_both_warnings_order(self):
        result = recommend(2, 2, "train_small")
        self.assertEqual(len(result["warnings"]), 2)
        self.assertIn("メモリが 4 GB", result["warnings"][0])
        self.assertIn("GPU メモリが少ない", result["warnings"][1])

    # {"責務":{"test_reason_names_tier_and_goal":"理由の文に区分と目的の名前が含まれることを確かめる"},"処理":["小規模と対話の組で理由の文を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_reason_names_tier_and_goal(self):
        reason = recommend(4, 0, "chat")["reason"]
        self.assertIn("小規模", reason)
        self.assertIn("対話", reason)
        self.assertIn("chat_small", reason)

    # {"責務":{"test_result_shape":"戻り値が preset・reason・warnings の三つの鍵を持つことを確かめる"},"処理":["戻り値の鍵の集合を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_result_shape(self):
        result = recommend(16, 8, "translate")
        self.assertEqual(set(result.keys()), {"preset", "reason", "warnings"})
        self.assertIsInstance(result["warnings"], list)

    # {"責務":{"test_integer_inputs_accepted":"整数の容量も受け付けることを確かめる"},"処理":["整数の入力で推薦名を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_integer_inputs_accepted(self):
        self.assertEqual(recommend(0, 0, "proofread")["preset"], "proofread_small")

    # {"責務":{"test_bad_goal_raises":"未登録の目的で ValueError になることを確かめる"},"処理":["未知の文字列と None と大文字で例外を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_bad_goal_raises(self):
        for goal in ("unknown", None, "CHAT", "classify"):
            with self.subTest(goal=goal):
                with self.assertRaises(ValueError):
                    recommend(8, 8, goal)

    # {"責務":{"test_negative_raises":"負の容量で ValueError になることを確かめる"},"処理":["RAM と VRAM の両方で負の値を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            recommend(-1, 0, "chat")
        with self.assertRaises(ValueError):
            recommend(8, -0.5, "chat")

    # {"責務":{"test_bool_raises":"bool の容量で ValueError になることを確かめる"},"処理":["True と False を RAM と VRAM に入れて例外を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_bool_raises(self):
        with self.assertRaises(ValueError):
            recommend(True, 0, "chat")
        with self.assertRaises(ValueError):
            recommend(8, False, "chat")

    # {"責務":{"test_nan_and_inf_raise":"NaN と無限大の容量で ValueError になることを確かめる"},"処理":["NaN と inf を RAM と VRAM に入れて例外を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_nan_and_inf_raise(self):
        for bad in (math.nan, math.inf):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    recommend(bad, 0, "chat")
                with self.assertRaises(ValueError):
                    recommend(8, bad, "chat")

    # {"責務":{"test_non_number_raises":"文字列の容量で ValueError になることを確かめる"},"処理":["文字列を RAM に入れて例外を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_non_number_raises(self):
        with self.assertRaises(ValueError):
            recommend("8", 0, "chat")

    # {"責務":{"test_preset_table_covers_all_goals":"推薦表が全ての目的を持つことを確かめる"},"処理":["表のキーと GOALS を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_preset_table_covers_all_goals(self):
        self.assertEqual(set(preset_table().keys()), set(GOALS))

    # {"責務":{"test_preset_table_contents":"推薦表の候補が推薦結果と一致することを確かめる"},"処理":["対話と学習の候補を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_preset_table_contents(self):
        table = preset_table()
        self.assertEqual(table["chat"], ["chat_small", "chat_medium", "chat_large"])
        self.assertEqual(table["train_small"], ["train_small_offload", "train_small_full"])

    # {"責務":{"test_preset_table_is_copy":"推薦表の返り値を書き換えても内部の表が変わらないことを確かめる"},"処理":["返り値の list を書き換えて次の呼び出しで元に戻っているか確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_preset_table_is_copy(self):
        table = preset_table()
        table["chat"].append("broken")
        self.assertNotIn("broken", preset_table()["chat"])


if __name__ == "__main__":
    unittest.main()
