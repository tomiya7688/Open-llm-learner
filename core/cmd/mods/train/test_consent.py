# 保護者の同意の記録と許可の判定（consent.py）の試験（U2008）。標準ライブラリの unittest を使う。
# {"責務":{"module":"record_consent と is_allowed の正常系と拒否の系を確かめる"},
#  "処理":["記録の作成","許可の判定","範囲違いの拒否","日時の形式の検査","長い値と氏名らしい値の拒否","記録が空の時の判定"],
#  "引数":{},"戻り値":{},"副作用":{}}
import unittest

import consent

# 試験で使う日時（形式の正しい値）
_AT = "2026-12-14T09:30:00"


# {"責務":{"ConsentRecordTest":"record_consent の作成と検査を試験する"}}
class ConsentRecordTest(unittest.TestCase):

    # {"責務":{"test_record_is_created":"役割・範囲・日時を持つ記録が作られることを確かめる"}}
    def test_record_is_created(self):
        rec = consent.record_consent("保護者", "範囲A", _AT)
        self.assertEqual(rec, {"guardian": "保護者", "scope": "範囲A", "at": _AT})

    # {"責務":{"test_guardian_is_trimmed":"前後の空白が取り除かれることを確かめる"}}
    def test_guardian_is_trimmed(self):
        rec = consent.record_consent("  保護者  ", "範囲A", _AT)
        self.assertEqual(rec["guardian"], "保護者")

    # {"責務":{"test_bad_datetime_format_is_rejected":"日時の形式が違う時に拒否されることを確かめる"}}
    def test_bad_datetime_format_is_rejected(self):
        for bad in ["2026/12/14 09:30:00", "2026-12-14", "2026-12-14T09:30", "2026-12-14T09:30:00Z", "2026-13-01T00:00:00", 20261214, None]:
            with self.subTest(at=bad):
                with self.assertRaises(ValueError):
                    consent.record_consent("保護者", "範囲A", bad)

    # {"責務":{"test_long_guardian_is_rejected":"40 文字を超える値（氏名のような長い値）が拒否されることを確かめる"}}
    def test_long_guardian_is_rejected(self):
        with self.assertRaises(ValueError):
            consent.record_consent("保" * 41, "範囲A", _AT)

    # {"責務":{"test_guardian_at_limit_is_accepted":"ちょうど 40 文字の役割の語は受け付けることを確かめる"}}
    def test_guardian_at_limit_is_accepted(self):
        rec = consent.record_consent("保" * 40, "範囲A", _AT)
        self.assertEqual(len(rec["guardian"]), 40)

    # {"責務":{"test_personal_looking_guardian_is_rejected":"数字・@・空白・URL を含む値（連絡先や氏名らしい値）が拒否されることを確かめる"}}
    def test_personal_looking_guardian_is_rejected(self):
        for bad in ["保護者 太郎", "保護者01", "guardian@example", "https://example", "保護者\n太郎", "   ", ""]:
            with self.subTest(guardian=bad):
                with self.assertRaises(ValueError):
                    consent.record_consent(bad, "範囲A", _AT)

    # {"責務":{"test_empty_scope_is_rejected":"空の範囲が拒否されることを確かめる"}}
    def test_empty_scope_is_rejected(self):
        with self.assertRaises(ValueError):
            consent.record_consent("保護者", "  ", _AT)


# {"責務":{"ConsentAllowedTest":"is_allowed の判定を試験する"}}
class ConsentAllowedTest(unittest.TestCase):

    # {"責務":{"test_allowed_when_scope_matches":"同じ範囲の記録があれば許可されることを確かめる"}}
    def test_allowed_when_scope_matches(self):
        records = [consent.record_consent("保護者", "範囲A", _AT)]
        self.assertTrue(consent.is_allowed(records, "範囲A"))

    # {"責務":{"test_other_scope_is_denied":"範囲が違う記録では許可されないことを確かめる"}}
    def test_other_scope_is_denied(self):
        records = [consent.record_consent("保護者", "範囲A", _AT)]
        self.assertFalse(consent.is_allowed(records, "範囲B"))

    # {"責務":{"test_empty_records_deny":"記録が空の時は許可されないことを確かめる"}}
    def test_empty_records_deny(self):
        self.assertFalse(consent.is_allowed([], "範囲A"))

    # {"責務":{"test_default_empty_scope_set_denies_everything":"既定で空の範囲の集合は、どの範囲も許可しないことを確かめる"}}
    def test_default_empty_scope_set_denies_everything(self):
        self.assertFalse(consent.is_allowed([], "範囲A"))
        self.assertFalse(consent.is_allowed([], "範囲B"))

    # {"責務":{"test_empty_scope_argument_is_rejected":"判定の範囲が空の時に拒否されることを確かめる"}}
    def test_empty_scope_argument_is_rejected(self):
        with self.assertRaises(ValueError):
            consent.is_allowed([], "")


if __name__ == "__main__":
    unittest.main()
