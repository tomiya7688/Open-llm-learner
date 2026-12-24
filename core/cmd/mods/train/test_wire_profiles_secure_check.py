#!/usr/bin/env python3
# 利用者の保存先（wire_local_profiles_check）と保存データの暗号化（wire_secure_store_check）の wire の試験（unittest）。
# 正常系（登録・一覧・取り出し、暗号化・復号）、必須キー欠落・型違い・空（ValueError）、params の型違い（TypeError）、
# 未登録の名前、間違ったパスワード、パスワードや平文が結果・エラーに含まれないこと、OP_NAME と登録（assist_ops_profiles）を確かめる。
# {"責務":{"TestWireProfilesSecureCheck":"二つの wire の run と OP_NAME が設計どおりで、不正な入力を TypeError・ValueError にし、秘密の値を結果に含めないことを確かめる"},
#  "処理":["保存先の登録・一覧・取り出しと検査を確かめる","暗号化と復号、パスワードの検査を確かめる","秘密の値が結果とエラーに出ないことを確かめる","OP_NAME と OPS への登録を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダの中だけに書く（試験の終わりに消える）"}}
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops_profiles  # noqa: E402
import trainer  # noqa: E402
import wire_local_profiles_check as profiles  # noqa: E402
import wire_secure_store_check as secure  # noqa: E402
from wire_test_support import make_temp_dir  # noqa: E402

PASSWORD = "秘密の合言葉abc"
PLAIN = "秘密のメモ本文"


# {"責務":"保存先の wire の振る舞いを確かめる","処理":["正常系の登録・一覧・取り出しを確かめる","欠落・型違い・空・未対応の操作を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"一時フォルダ内のみ"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestWireLocalProfilesCheck(unittest.TestCase):
    # {"責務":"一時フォルダと保存ファイル、保存先のフォルダを用意する","処理":["一時フォルダを作る","保存ファイルと既存の保存先フォルダのパスを決める"],"引数":{},"戻り値":{"型":"なし","内容":"self に用意した値を入れる"},"副作用":{"ファイル":"一時フォルダを作る"},"エラー":{"AssertionError":"なし"}}
    def setUp(self):
        tmp_path, self._cleanup_tmp = make_temp_dir()
        self.base = Path(tmp_path)
        self.store = str(self.base / "profiles.json")
        self.root = str(self.base / "family_a")
        Path(self.root).mkdir()

    # {"責務":"一時フォルダを消す","処理":["一時フォルダを後始末する"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"一時フォルダを消す"},"エラー":{"AssertionError":"なし"}}
    def tearDown(self):
        self._cleanup_tmp()

    # {"責務":"登録から一覧・取り出しまでの正常系を確かめる","処理":["登録し、結果の名前と保存先を確かめる","一覧と取り出しで同じ保存先が返ることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"一時フォルダ内のみ"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_add_list_root_of(self):
        added = profiles.run({"action": "add", "store_path": self.store, "name": "家族A", "root": self.root})
        self.assertEqual(added["name"], "家族A")
        # 保存先は絶対パスにそろえて保存される
        self.assertEqual(added["root"], os.path.abspath(self.root))
        listed = profiles.run({"action": "list", "store_path": self.store})
        self.assertEqual([p["name"] for p in listed["profiles"]], ["家族A"])
        got = profiles.run({"action": "root_of", "store_path": self.store, "name": "家族A"})
        self.assertEqual(got, {"name": "家族A", "root": added["root"]})

    # {"責務":"保存ファイルが無い時の一覧は空になることを確かめる","処理":["存在しない保存ファイルで list する"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_list_empty_when_no_store(self):
        self.assertEqual(profiles.run({"action": "list", "store_path": self.store}), {"profiles": []})

    # {"責務":"未登録の名前と重複の登録が ValueError になることを確かめる","処理":["未登録の名前で root_of する","同じ名前で add を二回する"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"一時フォルダ内のみ"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_unknown_name_and_duplicate(self):
        with self.assertRaises(ValueError):
            profiles.run({"action": "root_of", "store_path": self.store, "name": "無い人"})
        profiles.run({"action": "add", "store_path": self.store, "name": "家族A", "root": self.root})
        with self.assertRaises(ValueError):
            profiles.run({"action": "add", "store_path": self.store, "name": "家族A", "root": self.root})

    # {"責務":"存在しない保存先と不正な名前が ValueError になることを確かめる","処理":["存在しないフォルダを add する","21 文字の名前を add する"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_bad_root_and_long_name(self):
        with self.assertRaises(ValueError):
            profiles.run({"action": "add", "store_path": self.store, "name": "a", "root": str(self.base / "無い")})
        with self.assertRaises(ValueError):
            profiles.run({"action": "add", "store_path": self.store, "name": "a" * 21, "root": self.root})

    # {"責務":"params の型違い（TypeError）と、必須の項目の欠落・型違い・空・未対応の操作（ValueError）を確かめる","処理":["dict 以外を渡す","必須キーを抜く・型を変える・空にする","未対応の action を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_invalid_params(self):
        for bad in (None, [], "x"):
            with self.assertRaises(TypeError):
                profiles.run(bad)
        with self.assertRaises(ValueError):
            profiles.run({"store_path": self.store})
        with self.assertRaises(ValueError):
            profiles.run({"action": 1, "store_path": self.store})
        with self.assertRaises(ValueError):
            profiles.run({"action": "delete", "store_path": self.store})
        with self.assertRaises(ValueError):
            profiles.run({"action": "list", "store_path": ""})
        with self.assertRaises(ValueError):
            profiles.run({"action": "add", "store_path": self.store, "name": "a", "root": None})
        with self.assertRaises(ValueError):
            profiles.run({"action": "root_of", "store_path": self.store})

    # {"責務":"OP_NAME の値を確かめる","処理":["定数の文字列を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_op_name(self):
        self.assertEqual(profiles.OP_NAME, "utility_local_profiles_op")


# {"責務":"暗号化の wire の振る舞いを確かめる","処理":["seal と open の往復を確かめる","欠落・型違い・短いパスワード・間違ったパスワードを確かめる","秘密の値が結果とエラーに出ないことを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"一時フォルダ内のみ"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestWireSecureStoreCheck(unittest.TestCase):
    # {"責務":"一時フォルダと保存先のパスを用意する","処理":["一時フォルダを作る","保存先のパスを決める"],"引数":{},"戻り値":{"型":"なし","内容":"self に用意した値を入れる"},"副作用":{"ファイル":"一時フォルダを作る"},"エラー":{"AssertionError":"なし"}}
    def setUp(self):
        tmp_path, self._cleanup_tmp = make_temp_dir()
        self.path = str(Path(tmp_path) / "secret.bin")

    # {"責務":"一時フォルダを消す","処理":["一時フォルダを後始末する"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"一時フォルダを消す"},"エラー":{"AssertionError":"なし"}}
    def tearDown(self):
        self._cleanup_tmp()

    # {"責務":"seal と open の往復が元の文字列に戻ることを確かめる","処理":["seal で保存し、結果に平文とパスワードが無いことを確かめる","open で読み、元の文字列と同じことを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"一時フォルダ内のみ"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_seal_open_round_trip(self):
        saved = secure.run({"action": "seal", "path": self.path, "password": PASSWORD, "text": PLAIN})
        self.assertEqual(saved, {"saved": True, "path": self.path})
        self.assertNotIn(PLAIN, repr(saved))
        self.assertNotIn(PASSWORD, repr(saved))
        opened = secure.run({"action": "open", "path": self.path, "password": PASSWORD})
        self.assertEqual(opened, {"text": PLAIN})

    # {"責務":"保存データに平文が含まれないことを確かめる","処理":["seal 後のファイルを読み、平文の文字列が無いことを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"一時フォルダ内のみ"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_stored_file_has_no_plaintext(self):
        secure.run({"action": "seal", "path": self.path, "password": PASSWORD, "text": PLAIN})
        with open(self.path, "rb") as f:
            data = f.read()
        self.assertNotIn(PLAIN.encode("utf-8"), data)

    # {"責務":"間違ったパスワードと短いパスワードが ValueError になり、エラーに値を含まないことを確かめる","処理":["別のパスワードで open する","8 文字未満のパスワードで open する"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"一時フォルダ内のみ"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_wrong_and_short_password(self):
        secure.run({"action": "seal", "path": self.path, "password": PASSWORD, "text": PLAIN})
        with self.assertRaises(ValueError) as cm:
            secure.run({"action": "open", "path": self.path, "password": "別の合言葉です"})
        self.assertNotIn(PLAIN, str(cm.exception))
        with self.assertRaises(ValueError) as cm:
            secure.run({"action": "open", "path": self.path, "password": "abc"})
        self.assertNotIn("abc", str(cm.exception))

    # {"責務":"必須の項目の欠落・型違い・空と、未対応の操作が ValueError になることを確かめる","処理":["必須キーを抜く・型を変える・空にする","action を未対応の値にする","seal で text を抜く"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_invalid_fields(self):
        for bad in (None, [], 3):
            with self.assertRaises(TypeError):
                secure.run(bad)
        with self.assertRaises(ValueError):
            secure.run({"path": self.path, "password": PASSWORD})
        with self.assertRaises(ValueError):
            secure.run({"action": "open", "path": self.path, "password": 12345678})
        with self.assertRaises(ValueError):
            secure.run({"action": "open", "path": "", "password": PASSWORD})
        with self.assertRaises(ValueError):
            secure.run({"action": "open", "path": self.path, "password": ""})
        with self.assertRaises(ValueError):
            secure.run({"action": "delete", "path": self.path, "password": PASSWORD})
        with self.assertRaises(ValueError):
            secure.run({"action": "seal", "path": self.path, "password": PASSWORD})
        with self.assertRaises(ValueError):
            secure.run({"action": "seal", "path": self.path, "password": PASSWORD, "text": 5})
        # seal の結果エラーにも、短いパスワードの値は含まれない
        with self.assertRaises(ValueError) as cm:
            secure.run({"action": "seal", "path": self.path, "password": "短い", "text": PLAIN})
        self.assertNotIn("短い", str(cm.exception))
        self.assertNotIn(PLAIN, str(cm.exception))

    # {"責務":"OP_NAME の値を確かめる","処理":["定数の文字列を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_op_name(self):
        self.assertEqual(secure.OP_NAME, "utility_secure_store_op")


# {"責務":"二つの op が OPS に登録され、検査の誤りが InputError になることを確かめる","処理":["OPS の鍵を確かめる","未知の入力を渡して InputError になることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestAssistOpsProfilesRegistry(unittest.TestCase):
    # {"責務":"OPS の鍵と、包んだ op の InputError の変換を確かめる","処理":["二つの鍵が揃うことを確かめる","型違いの要求で InputError になることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_registered_ops_wrap_errors(self):
        self.assertIn("utility_local_profiles_op", assist_ops_profiles.OPS)
        self.assertIn("utility_secure_store_op", assist_ops_profiles.OPS)
        with self.assertRaises(trainer.InputError):
            assist_ops_profiles.OPS["utility_local_profiles_op"]({"action": "list"})
        with self.assertRaises(trainer.InputError):
            assist_ops_profiles.OPS["utility_secure_store_op"]({"action": "open", "path": "x", "password": "短"})


if __name__ == "__main__":
    unittest.main()
