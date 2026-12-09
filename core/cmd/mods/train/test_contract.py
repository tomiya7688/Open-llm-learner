#!/usr/bin/env python3
# Runtime Capability Contract の宣言の試験: 必須項目、種別の一致、未知の Runtime の拒否。
# {"責務":{"ContractTest":"宣言が契約の必須項目を持ち、判断の種別と一致し、食い違いを拒否することを確かめる"},
#  "処理":["全 Runtime の宣言を検査する","必須項目の欠けと種別の食い違いを作って拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contract  # noqa: E402
import judgment  # noqa: E402


class ContractTest(unittest.TestCase):
    # {"責務":{"ContractTest":"Capability 宣言の検査"},
    #  "処理":["宣言の成功と拒否"],"引数":[],"戻り値":[],"副作用":{}}

    def test_every_runtime_declares_required_fields(self):
        # 全 Runtime の宣言が必須項目を持ち、判断の種別と一致する
        self.assertEqual(set(contract.DECLARATIONS), set(judgment.RUNTIMES))
        for name in judgment.RUNTIMES:
            decl = contract.declare(name)
            for key in contract.REQUIRED:
                self.assertIn(key, decl)

    def test_native_declares_seeded_determinism(self):
        # 純正 Runtime は seed と貪欲法で決定的に生成できると宣言する
        self.assertTrue(contract.declare("native")["determinism"]["seed"])

    def test_missing_field_is_rejected(self):
        # 必須項目が欠けた宣言は拒否
        saved = dict(contract.DECLARATIONS["native"])
        try:
            del contract.DECLARATIONS["native"]["batching"]
            with self.assertRaises(ValueError):
                contract.declare("native")
        finally:
            contract.DECLARATIONS["native"] = saved

    def test_kind_mismatch_is_rejected(self):
        # 宣言の出力種別が judgment と食い違う場合は拒否
        saved = dict(contract.DECLARATIONS["native"])
        try:
            contract.DECLARATIONS["native"] = dict(saved, output=["label"])
            with self.assertRaises(ValueError):
                contract.declare("native")
        finally:
            contract.DECLARATIONS["native"] = saved

    def test_unknown_runtime_is_rejected(self):
        # 未知の Runtime は拒否
        with self.assertRaises(ValueError):
            contract.declare("nope")


if __name__ == "__main__":
    unittest.main()
