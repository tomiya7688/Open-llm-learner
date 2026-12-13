#!/usr/bin/env python3
# 退避の提案と選択の記録（spill_offer.py・U949）の試験。空きが無い時は提案しない、提案だけでは設定が変わらない、はい の時だけ有効になる、未知の選択は拒否する、を確かめる。
# {"責務":{"SpillOfferTest":"提案の有無、提案だけで設定が変わらないこと、はい の時だけ有効になること、未知の選択の拒否"},
#  "処理":["空きが 0 の時は提案しない","提案だけでは cfg と記録が変わらない","はい の時だけ spill_dir と上限が入り、退避が開ける","未知の選択と、提案が無いのに はい は拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spill  # noqa: E402
import spill_offer  # noqa: E402

NEED = {"need_bytes": 1 << 30}  # 資源が 1 GB 足りない想定の資源の状態


class SpillOfferTest(unittest.TestCase):
    # {"責務":{"test_no_offer_when_no_free_space":"退避先の空きが無い（0）時は、資源が足りていても提案しない"},
    #  "処理":["空きを 0 にして offer を呼ぶ","offer が偽で、文言が空なことを見る"]}
    def test_no_offer_when_no_free_space(self):
        with tempfile.TemporaryDirectory() as d:
            res = spill_offer.offer(NEED, d, 0)
            self.assertFalse(res["offer"])
            self.assertEqual(res["text"], "")
            self.assertEqual(res["limit_bytes"], 0)

    # {"責務":{"test_offer_only_does_not_change_settings":"提案を出すだけでは、設定の辞書も記録の保存先も変わらない"},
    #  "処理":["cfg を複製して、提案を出す前後で比べる","記録の保存先に spill_offer.json が無いことを見る"]}
    def test_offer_only_does_not_change_settings(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = {"out_dir": d, "spill_dir": "", "spill_limit_bytes": 0}
            before = copy.deepcopy(cfg)
            with mock.patch("spill_offer.user_profile.spill_default",
                            return_value={"suggest": True, "limit_bytes": 1 << 20, "reason": ""}):
                res = spill_offer.offer(NEED, d, 1 << 40)
            self.assertTrue(res["offer"])
            self.assertEqual(cfg, before)
            self.assertFalse(os.path.exists(os.path.join(d, spill_offer.RECORD_NAME)))

    # {"責務":{"test_yes_enables_spill_only_then":"はい の時だけ spill_dir と上限が入り、既存の open_spill で退避が開く。いいえ・あとで は設定を変えない"},
    #  "処理":["提案（上限を 1 MB に固定）を作る","いいえ・あとで では cfg が変わらないことを見る","はい では cfg に spill_dir と上限が入り、open_spill が領域を返すことを見る","記録ファイルに選択が残ることを見る"]}
    def test_yes_enables_spill_only_then(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as spill_root:
            cfg = {"out_dir": d, "spill_dir": "", "spill_limit_bytes": 0}
            with mock.patch("spill_offer.user_profile.spill_default",
                            return_value={"suggest": True, "limit_bytes": 1 << 20, "reason": ""}):
                offered = spill_offer.offer(NEED, spill_root, 1 << 40)
            for choice in ("いいえ", "あとで"):
                res = spill_offer.record_choice(choice, d, cfg, offered)
                self.assertFalse(res["enabled"])
                self.assertEqual(res["cfg"], cfg)
            res = spill_offer.record_choice("はい", d, cfg, offered)
            self.assertTrue(res["enabled"])
            self.assertEqual(res["cfg"]["spill_dir"], spill_root)
            self.assertEqual(res["cfg"]["spill_limit_bytes"], 1 << 20)
            area, _ = spill.open_spill(res["cfg"])
            self.assertIsNotNone(area)
            area.cleanup()
            with open(os.path.join(d, spill_offer.RECORD_NAME), encoding="utf-8") as f:
                self.assertEqual(json.load(f)["choice"], "はい")

    # {"責務":{"test_unknown_choice_is_rejected":"はい・いいえ・あとで 以外の選択は、記録せず拒否する"},
    #  "処理":["未知の値を入れて例外を見る","記録ファイルが作られていないことを見る"]}
    def test_unknown_choice_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = {"out_dir": d}
            for bad in ("yes", "はい ", "", "保留", None, 1):
                with self.assertRaises(spill_offer.SpillOfferError):
                    spill_offer.record_choice(bad, d, cfg, {"offer": False})
            self.assertFalse(os.path.exists(os.path.join(d, spill_offer.RECORD_NAME)))

    # {"責務":{"test_yes_without_offer_is_rejected":"提案が無いのに はい を選んだ時は、有効にせず拒否する"},
    #  "処理":["提案が偽の辞書で はい を送る","SpillOfferError を見る"]}
    def test_yes_without_offer_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = {"out_dir": d, "spill_dir": "", "spill_limit_bytes": 0}
            with self.assertRaises(spill_offer.SpillOfferError):
                spill_offer.record_choice("はい", d, cfg, {"offer": False})
            self.assertEqual(cfg["spill_dir"], "")


if __name__ == "__main__":
    unittest.main()
