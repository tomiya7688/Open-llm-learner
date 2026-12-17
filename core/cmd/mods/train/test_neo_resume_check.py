# neo_resume_check の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"署名の比較による再開の可否、違うキー名の報告、解析できない署名の拒否を試験する"}}
import unittest

from neo_resume_check import can_resume
from neo_signature import signature


class CanResumeTest(unittest.TestCase):
    # {"責務":{"CanResumeTest":"can_resume の判定と理由、拒否する入力を試験する"}}

    # 試験名: 同じ署名なら再開でき、理由に「再開できます」が入る
    def test_same_signature_can_resume(self):
        sig = signature("a,b", 8, 2, 4, 100)
        result = can_resume(sig, sig)
        self.assertTrue(result["ok"])
        self.assertIn("再開できます", result["reason"])

    # 試験名: 層の並びが違えば、再開できず、理由に layers が入る
    def test_layer_difference_reports_layers(self):
        saved = signature("a,b", 8, 2, 4, 100)
        current = signature("b,a", 8, 2, 4, 100)
        result = can_resume(saved, current)
        self.assertFalse(result["ok"])
        self.assertIn("layers", result["reason"])
        self.assertNotIn("dim", result["reason"])

    # 試験名: 複数のキーが違えば、違うキーをすべて理由に入れる
    def test_multiple_differences_are_all_reported(self):
        saved = signature("a", 8, 2, 4, 100)
        current = signature("a", 16, 2, 4, 200)
        result = can_resume(saved, current)
        self.assertFalse(result["ok"])
        self.assertIn("dim", result["reason"])
        self.assertIn("vocab", result["reason"])
        self.assertNotIn("heads", result["reason"])

    # 試験名: 片方にしかないキーも、違うキーとして報告する
    def test_missing_key_is_reported(self):
        result = can_resume("a=1;b=2", "a=1")
        self.assertFalse(result["ok"])
        self.assertIn("b", result["reason"])
        self.assertNotIn("a", result["reason"].split("違うキー: ")[1])

    # 試験名: 解析できない署名（空、= が無い、キーか値が空、キーの重複）は ValueError になる
    def test_unparseable_signature_raises_value_error(self):
        with self.assertRaises(ValueError):
            can_resume("", "a=1")
        with self.assertRaises(ValueError):
            can_resume("a=1", "layers")
        with self.assertRaises(ValueError):
            can_resume("=1", "a=1")
        with self.assertRaises(ValueError):
            can_resume("a=", "a=1")
        with self.assertRaises(ValueError):
            can_resume("a=1;a=2", "a=1")

    # 試験名: 文字列でない入力は TypeError になる
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            can_resume(None, "a=1")
        with self.assertRaises(TypeError):
            can_resume("a=1", 1)


if __name__ == "__main__":
    unittest.main()
