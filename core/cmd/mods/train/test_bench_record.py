# bench_record.make_record の試験（Issue #136）。正常系、欠損の None、範囲外・型違いの ValueError を確かめる。
# {"責務":{"module":"make_record の記録形式と検査を確かめる"},
#  "処理":["正常な入力で全項目が入ることを確かめる","欠けた項目が None になることを確かめる","負の bpb・seed の文字列を ValueError で拒否することを確かめる"],
#  "補足":"外部への通信・ファイルの読み書きは行わない。"}
import unittest

from bench_record import make_record


class MakeRecordTest(unittest.TestCase):
    # {"責務":{"test_normal_record":"全項目を与えた時に、その値がそのまま辞書に入ることを確かめる"},
    #  "処理":["全項目を与えて make_record を呼ぶ","辞書の各キーと値を照合する"],
    #  "戻り値":"なし（失敗時は assert で報告する）"}
    def test_normal_record(self):
        rec = make_record("tiny-a", "gpt-small", 1.25, 0.61, 4.0, 2.5, 1800.0, 35.0, 42)
        self.assertEqual(rec, {
            "name": "tiny-a",
            "arch": "gpt-small",
            "bpb": 1.25,
            "task_acc": 0.61,
            "ram_gb": 4.0,
            "vram_gb": 2.5,
            "tokens_per_sec": 1800.0,
            "watt": 35.0,
            "seed": 42,
        })

    # {"責務":{"test_missing_fields_become_none":"欠けた項目が None として残ることを確かめる"},
    #  "処理":["bpb 以外の数値と名前・構成を None にして呼ぶ","None の項目が None のまま辞書に入ることを確かめる"],
    #  "戻り値":"なし（失敗時は assert で報告する）"}
    def test_missing_fields_become_none(self):
        rec = make_record(None, None, 0.9, None, None, None, None, None, None)
        self.assertIsNone(rec["name"])
        self.assertIsNone(rec["arch"])
        self.assertEqual(rec["bpb"], 0.9)
        self.assertIsNone(rec["task_acc"])
        self.assertIsNone(rec["ram_gb"])
        self.assertIsNone(rec["vram_gb"])
        self.assertIsNone(rec["tokens_per_sec"])
        self.assertIsNone(rec["watt"])
        self.assertIsNone(rec["seed"])

    # {"責務":{"test_negative_bpb_rejected":"負の bpb が ValueError になることを確かめる"},
    #  "処理":["bpb に -0.1 を与えて呼ぶ","ValueError が出ることを確かめる"],
    #  "戻り値":"なし（失敗時は assert で報告する）"}
    def test_negative_bpb_rejected(self):
        with self.assertRaises(ValueError):
            make_record("m", "a", -0.1, None, None, None, None, None, 0)

    # {"責務":{"test_seed_string_rejected":"seed が文字列の時に ValueError になることを確かめる"},
    #  "処理":["seed に文字列 \"42\" を与えて呼ぶ","ValueError が出ることを確かめる"],
    #  "戻り値":"なし（失敗時は assert で報告する）"}
    def test_seed_string_rejected(self):
        with self.assertRaises(ValueError):
            make_record("m", "a", 1.0, None, None, None, None, None, "42")


if __name__ == "__main__":
    unittest.main()
