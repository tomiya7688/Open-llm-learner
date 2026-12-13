# 実験の再現用の設定の書き出しと読込の試験（U1308）。一時フォルダだけを使う。
# {"責務":{"test_repro_bundle":"repro_bundle の書き出し・読込・トークンの除外・種と版の記録・壊れたファイルの拒否を確かめる"},
#  "処理":["書き出して読むと同じ要求に戻る","トークンの値がファイルに含まれない","乱数の種と版が含まれる","版が無い時は「不明」になる","壊れたファイルの読み込みはエラーになる"],
#  "引数":{},"戻り値":"なし","副作用":"一時フォルダを使う"}
import json
import os
import tempfile
import unittest

import repro_bundle

TOKEN_VALUE = "hf_test_secret_value_0123456789"  # 試験用の偽のトークン。ファイルに現れてはいけない


# {"責務":{"ReproBundleTest":"repro_bundle の単体試験"},"引数":{},"戻り値":{},"副作用":{}}
class ReproBundleTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダと学習の要求の例を用意する"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "repro.json")
        self.req = {
            "dataset": "corpus.txt",
            "out_dir": "models/a",
            "arch": "lstm",
            "steps": 300,
            "seed": 42,
            "version": "1.2.3",
            "resource_modes": {"cpu": "limited"},
            "time_window": {"start": "22:00", "end": "07:00"},
        }

    # {"責務":{"test_round_trip_returns_same_request":"書き出して読むと同じ要求に戻る"},"引数":{},"戻り値":"なし"}
    def test_round_trip_returns_same_request(self):
        repro_bundle.write_repro_bundle(self.req, self.path)
        self.assertEqual(repro_bundle.read_repro_bundle(self.path), self.req)

    # {"責務":{"test_token_value_is_not_written":"トークンの鍵と値は、ネストも含めてファイルに書かれない"},"引数":{},"戻り値":"なし"}
    def test_token_value_is_not_written(self):
        req = dict(self.req, HF_TOKEN=TOKEN_VALUE, token=TOKEN_VALUE, nested={"api_token": TOKEN_VALUE, "keep": 1})
        repro_bundle.write_repro_bundle(req, self.path)
        with open(self.path, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn(TOKEN_VALUE, text)
        self.assertNotIn("HF_TOKEN", text)
        back = repro_bundle.read_repro_bundle(self.path)
        self.assertNotIn("HF_TOKEN", back)
        self.assertEqual(back["nested"], {"keep": 1})

    # {"責務":{"test_seed_and_version_are_recorded":"乱数の種と版がファイルに含まれる"},"引数":{},"戻り値":"なし"}
    def test_seed_and_version_are_recorded(self):
        repro_bundle.write_repro_bundle(self.req, self.path)
        with open(self.path, encoding="utf-8") as f:
            bundle = json.load(f)
        self.assertEqual(bundle["seed"], 42)
        self.assertEqual(bundle["version"], "1.2.3")
        self.assertEqual(bundle["format"], repro_bundle.FORMAT)

    # {"責務":{"test_missing_version_is_unknown":"版が無い要求は版を「不明」と書く"},"引数":{},"戻り値":"なし"}
    def test_missing_version_is_unknown(self):
        req = {k: v for k, v in self.req.items() if k != "version"}
        repro_bundle.write_repro_bundle(req, self.path)
        with open(self.path, encoding="utf-8") as f:
            bundle = json.load(f)
        self.assertEqual(bundle["version"], "不明")
        self.assertEqual(repro_bundle.read_repro_bundle(self.path), req)

    # {"責務":{"test_missing_seed_uses_default":"seed が無い要求は既定の種を書き、読み戻しても要求は変わらない"},"引数":{},"戻り値":"なし"}
    def test_missing_seed_uses_default(self):
        req = {k: v for k, v in self.req.items() if k != "seed"}
        bundle = repro_bundle.write_repro_bundle(req, self.path)
        self.assertEqual(bundle["seed"], repro_bundle.DEFAULT_SEED)
        self.assertEqual(repro_bundle.read_repro_bundle(self.path), req)

    # {"責務":{"test_broken_file_is_rejected":"壊れた・形式の違う・種が合わないファイルの読込はエラーになる"},"引数":{},"戻り値":"なし"}
    def test_broken_file_is_rejected(self):
        cases = {
            "not_json": "{ this is not json",
            "not_dict": json.dumps([1, 2]),
            "wrong_format": json.dumps({"format": "other", "format_version": 1, "request": {}, "seed": 0}),
            "wrong_format_version": json.dumps({"format": repro_bundle.FORMAT, "format_version": 99, "request": {}, "seed": 0}),
            "seed_mismatch": json.dumps({"format": repro_bundle.FORMAT, "format_version": 1, "request": {"seed": 5}, "seed": 6}),
            "secret_inside": json.dumps({"format": repro_bundle.FORMAT, "format_version": 1, "request": {"HF_TOKEN": TOKEN_VALUE}, "seed": 0}),
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                with open(self.path, "w", encoding="utf-8") as f:
                    f.write(text)
                with self.assertRaises(repro_bundle.ReproBundleError):
                    repro_bundle.read_repro_bundle(self.path)

    # {"責務":{"test_missing_file_is_error":"無いファイルの読込はエラーになる"},"引数":{},"戻り値":"なし"}
    def test_missing_file_is_error(self):
        with self.assertRaises(repro_bundle.ReproBundleError):
            repro_bundle.read_repro_bundle(os.path.join(self.tmp.name, "none.json"))

    # {"責務":{"test_non_dict_request_is_error":"要求が辞書でない、または seed が整数でない時は書き出しを拒否する"},"引数":{},"戻り値":"なし"}
    def test_non_dict_request_is_error(self):
        with self.assertRaises(repro_bundle.ReproBundleError):
            repro_bundle.write_repro_bundle(["not", "dict"], self.path)
        with self.assertRaises(repro_bundle.ReproBundleError):
            repro_bundle.write_repro_bundle({"seed": "abc"}, self.path)
        self.assertFalse(os.path.exists(self.path))


if __name__ == "__main__":
    unittest.main()
