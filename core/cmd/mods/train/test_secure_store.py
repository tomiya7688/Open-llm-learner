# 保存データの暗号化（U2107）の試験。往復、間違ったパスワード、壊れたファイル、短いパスワード、平文が残らないことを確かめる。
# {"責務":{"module":"secure_store の seal と open_sealed の正常系と拒否の動作を確かめる。cryptography が無ければ import の段階で失敗させ、skip しない"}}
import os
import tempfile
import unittest

import secure_store

PASSWORD = "correct-horse-battery"


# {"責務":{"SecureStoreTest":"seal と open_sealed の試験"}}
class SecureStoreTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダと保存先のパスを用意する"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "secret.bin")

    # {"責務":{"_names":"一時フォルダ内のファイル名の一覧を返す"}}
    def _names(self):
        return sorted(os.listdir(self._tmp.name))

    # {"責務":{"test_round_trip":"保存した文字列が同じ内容で読み出せる（日本語を含む）"}}
    def test_round_trip(self):
        text = "秘密のメモ: 生徒番号 0042\n改行も含む"
        secure_store.seal(self.path, PASSWORD, text)
        self.assertEqual(secure_store.open_sealed(self.path, PASSWORD), text)

    # {"責務":{"test_empty_string_round_trip":"空の文字列も往復できる"}}
    def test_empty_string_round_trip(self):
        secure_store.seal(self.path, PASSWORD, "")
        self.assertEqual(secure_store.open_sealed(self.path, PASSWORD), "")

    # {"責務":{"test_wrong_password_rejected":"間違ったパスワードは ValueError になる"}}
    def test_wrong_password_rejected(self):
        secure_store.seal(self.path, PASSWORD, "abc")
        with self.assertRaises(ValueError):
            secure_store.open_sealed(self.path, "wrong-password-1")

    # {"責務":{"test_corrupted_file_rejected":"暗号文が改ざんされていれば ValueError になる"}}
    def test_corrupted_file_rejected(self):
        secure_store.seal(self.path, PASSWORD, "abc")
        with open(self.path, "rb") as f:
            data = bytearray(f.read())
        data[-5] ^= 0x01  # 暗号文の末尾付近を 1 ビット変える
        with open(self.path, "wb") as f:
            f.write(bytes(data))
        with self.assertRaises(ValueError):
            secure_store.open_sealed(self.path, PASSWORD)

    # {"責務":{"test_truncated_file_rejected":"短すぎるファイルは ValueError になる"}}
    def test_truncated_file_rejected(self):
        with open(self.path, "wb") as f:
            f.write(b"short")
        with self.assertRaises(ValueError):
            secure_store.open_sealed(self.path, PASSWORD)

    # {"責務":{"test_non_fernet_content_rejected":"salt の後ろが Fernet の形式でなければ ValueError になる"}}
    def test_non_fernet_content_rejected(self):
        with open(self.path, "wb") as f:
            f.write(b"0" * secure_store.SALT_BYTES + b"not-a-fernet-token")
        with self.assertRaises(ValueError):
            secure_store.open_sealed(self.path, PASSWORD)

    # {"責務":{"test_short_password_rejected":"8 文字未満のパスワードは保存も読み出しも ValueError になる"}}
    def test_short_password_rejected(self):
        with self.assertRaises(ValueError):
            secure_store.seal(self.path, "1234567", "abc")
        self.assertFalse(os.path.exists(self.path))
        secure_store.seal(self.path, PASSWORD, "abc")
        with self.assertRaises(ValueError):
            secure_store.open_sealed(self.path, "1234567")

    # {"責務":{"test_password_boundary_accepted":"ちょうど 8 文字のパスワードは受け入れる"}}
    def test_password_boundary_accepted(self):
        secure_store.seal(self.path, "12345678", "abc")
        self.assertEqual(secure_store.open_sealed(self.path, "12345678"), "abc")

    # {"責務":{"test_plaintext_not_in_file":"保存ファイルに平文が含まれず、一時ファイルも残らない"}}
    def test_plaintext_not_in_file(self):
        text = "PLAINTEXT-MARKER-7f3a"
        secure_store.seal(self.path, PASSWORD, text)
        with open(self.path, "rb") as f:
            raw = f.read()
        self.assertNotIn(text.encode("utf-8"), raw)
        self.assertNotIn(b"PLAINTEXT", raw)
        self.assertEqual(self._names(), ["secret.bin"])

    # {"責務":{"test_salt_differs_per_save":"同じ内容でも保存のたびに salt が変わり、暗号文も変わる"}}
    def test_salt_differs_per_save(self):
        secure_store.seal(self.path, PASSWORD, "abc")
        with open(self.path, "rb") as f:
            first = f.read()
        secure_store.seal(self.path, PASSWORD, "abc")
        with open(self.path, "rb") as f:
            second = f.read()
        self.assertNotEqual(first[:secure_store.SALT_BYTES], second[:secure_store.SALT_BYTES])
        self.assertNotEqual(first, second)

    # {"責務":{"test_non_string_rejected":"文字列以外の値は保存を拒否し、ファイルを作らない"}}
    def test_non_string_rejected(self):
        with self.assertRaises(ValueError):
            secure_store.seal(self.path, PASSWORD, b"bytes")
        self.assertFalse(os.path.exists(self.path))


if __name__ == "__main__":
    unittest.main()
