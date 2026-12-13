#!/usr/bin/env python3
# 夜間コードレビューの既定の組の試験（U946・S7）。組を選んだ時だけ時間枠・資源の区分・目標が要求に入ることを、関数だけで確かめる。
# {"責務":{"module":"night_review.expand_preset の四つの場合（組を選ぶ・選ばない・時間枠の誤り・組の名前の誤り）を確かめる"},
#  "処理":["組を選ぶと時間枠と資源の区分と目標が入ることを確かめる","組を選ばない時は何も入らないことを確かめる","時間枠の値が不正なら拒否することを確かめる","組の名前が未知なら拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"書かない","外部":"なし（機器の情報は固定の値を渡す。LLM・ネットワークは使わない）"}}
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import night_review  # noqa: E402

HW = {"cores": 8, "ram_bytes": 16 * 2**30}  # 固定の機器の情報（論理コア 8 → 類型 G の割合 0.25 で threads は 2）
REQ = {"goal": "利用者の目標", "model_dir": "m", "max_steps": 3}  # 組を選ばない時の要求の例


class NightReviewTest(unittest.TestCase):
    # {"責務":{"test_preset_adds_window_and_modes":"組を選ぶと、既定の時間枠・類型 G の資源の区分・目標が要求に入ることを確かめる"},
    #  "処理":["preset を付けて展開する","time_window が既定の 22:00〜07:00 になることを確かめる","resource_modes が類型 G の値（threads 2・待機中の既定）になることを確かめる","goal が既定の目標になり、preset が残らないことを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"既定の値と違う時"}}
    def test_preset_adds_window_and_modes(self):
        req = dict(REQ, review_preset=night_review.PRESET_NAME)
        out = night_review.expand_preset(req, hw=HW)
        self.assertEqual(out["time_window"], {"start": "22:00", "end": "07:00"})
        self.assertNotIn("weekdays", out["time_window"])
        rm = out["resource_modes"]
        self.assertEqual(rm["idle_threads"], 2)  # floor(8 * 0.25)
        self.assertEqual(rm["busy_threads"], 2)
        self.assertEqual(rm["idle_nice"], 10)  # DEFAULTS のまま（類型 G の nice は既存の仕組みに無いため未反映）
        self.assertEqual(out["goal"], REQ["goal"])  # 利用者の目標を優先する
        self.assertNotIn("review_preset", out)
        self.assertEqual(req["review_preset"], night_review.PRESET_NAME)  # 元の要求は変えない

    # {"責務":{"test_preset_uses_user_values":"利用者が時間枠・資源の区分・目標を指定した時は、その値を優先することを確かめる"},
    #  "処理":["時間枠・資源・目標を指定して展開する","指定した値がそのまま残ることを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"利用者の値が上書きされた時"}}
    def test_preset_uses_user_values(self):
        win = {"start": "23:00", "end": "06:00", "weekdays": [0, 1]}
        rm = {"idle_threads": 1, "busy_threads": 1}
        req = dict(REQ, review_preset=night_review.PRESET_NAME, time_window=win, resource_modes=rm)
        out = night_review.expand_preset(req, hw=HW)
        self.assertEqual(out["time_window"], win)
        self.assertEqual(out["resource_modes"], rm)

    # {"責務":{"test_without_preset_adds_nothing":"組を選ばない時は、時間枠・資源の区分・目標の何も入らず、要求が同じに戻ることを確かめる"},
    #  "処理":["preset の無い要求を展開する","時間枠・資源の区分・目標が無いことを確かめる","展開の前後で要求が同じことを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"既定の挙動が変わった時"}}
    def test_without_preset_adds_nothing(self):
        req = {"model_dir": "m", "max_steps": 3}  # 目標を持たない要求（goal が入れば検出できる）
        before = copy.deepcopy(req)
        out = night_review.expand_preset(req, hw=HW)
        self.assertEqual(out, before)
        for key in ("time_window", "resource_modes", "goal"):
            self.assertNotIn(key, out)
        self.assertEqual(req, before)

    # {"責務":{"test_invalid_window_is_rejected":"時間枠の値が不正なら、理由付きで拒否することを確かめる"},
    #  "処理":["HH:MM でない時刻・範囲外の曜日・文字列でない値を、それぞれ展開する","どれも NightReviewError になることを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"不正な時間枠が通った時"}}
    def test_invalid_window_is_rejected(self):
        bad_windows = [
            {"start": "25:00", "end": "07:00"},
            {"start": "22:00", "end": "7時"},
            {"start": "22:00", "end": "07:00", "weekdays": [7]},
            {"start": 2200, "end": "07:00"},
        ]
        for win in bad_windows:
            with self.subTest(win=win):
                req = dict(REQ, review_preset=night_review.PRESET_NAME, time_window=win)
                with self.assertRaises(night_review.NightReviewError):
                    night_review.expand_preset(req, hw=HW)

    # {"責務":{"test_unknown_preset_is_rejected":"組の名前が未知なら、拒否することを確かめる"},
    #  "処理":["存在しない名前と空文字・数値を展開する","どれも NightReviewError になることを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"未知の名前が通った時"}}
    def test_unknown_preset_is_rejected(self):
        for name in ("未知の組", "", 1):
            with self.subTest(name=name):
                with self.assertRaises(night_review.NightReviewError):
                    night_review.expand_preset(dict(REQ, review_preset=name), hw=HW)


if __name__ == "__main__":
    unittest.main()
