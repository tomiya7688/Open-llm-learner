# neo_call（Z141）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"許可リストの neo_*_text 関数を名前と引数で呼ぶ neo_call の成功・拒否・型違い・空の名前を試験する"}}
import pathlib
import re
import unittest

from neo_call_op import _ALLOWED_NAMES, neo_call
from neo_elapsed_text import neo_elapsed_text


class NeoCallTest(unittest.TestCase):
    # {"責務":{"NeoCallTest":"neo_call の結果と拒否する入力を試験する"}}

    # 試験名: 許可された名前は、直接呼んだ時と同じ結果を返す
    def test_allowed_name_returns_same_value_as_direct_call(self):
        # 3661 秒は 01:01:01 になる
        result = neo_call({"name": "neo_elapsed_text", "args": [3661]})
        self.assertEqual(result, {"ok": True, "value": neo_elapsed_text(3661)})
        self.assertEqual(result["value"], "01:01:01")

    # 試験名: 許可リストにない名前は呼ばずに拒否する
    def test_name_outside_allowlist_is_rejected(self):
        # neo_call 自身や neo_*_text でない名前は許可されない
        for name in ["neo_call", "print", "neo_model_card_title_text_u8833"]:
            with self.subTest(name=name):
                result = neo_call({"name": name, "args": []})
                self.assertFalse(result["ok"])
                self.assertEqual(result["error"], "not_allowed")

    # 試験名: 引数の型が違う時は TypeError を辞書にして返し、例外を外へ出さない
    def test_wrong_argument_type_returns_error_dict(self):
        # 秒に文字列を渡すと、関数の TypeError が bad_args の辞書になる
        result = neo_call({"name": "neo_elapsed_text", "args": ["abc"]})
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"], "bad_args")

    # 試験名: 空の名前は許可リストを見る前に拒否する
    def test_empty_name_is_rejected(self):
        result = neo_call({"name": "", "args": []})
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"], "empty_name")

    # 試験名: 入力の形が不正な時は invalid_request を返す
    def test_malformed_request_returns_invalid_request(self):
        # request が dict でない、name が str でない、args が list でない
        cases = [
            "neo_elapsed_text",
            {"name": 1, "args": []},
            {"name": "neo_elapsed_text", "args": "3661"},
        ]
        for request in cases:
            with self.subTest(request=request):
                result = neo_call(request)
                self.assertFalse(result["ok"])
                self.assertEqual(result["error"], "invalid_request")

    # 試験名: 許可リストは neo_*_text の定義と一致する（ファイルから作った固定の一覧）
    def test_allowlist_matches_neo_text_definitions(self):
        # 同じフォルダの neo_*.py から、neo_ で始まり _text で終わる定義の名前を集める
        folder = pathlib.Path(__file__).resolve().parent
        pattern = re.compile(r"^def (neo_[A-Za-z0-9_]*_text)\(", re.M)
        found = set()
        for path in folder.glob("neo_*.py"):
            found.update(pattern.findall(path.read_text(encoding="utf-8")))
        self.assertEqual(set(_ALLOWED_NAMES), found)


if __name__ == "__main__":
    unittest.main()
