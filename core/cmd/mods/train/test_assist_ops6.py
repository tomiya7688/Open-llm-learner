# 学習データの作成の四つの op（utility_text_chunks・utility_code_records・utility_rule_pairs・utility_translation_check）の試験（U4001・U4002）。
# 各 op の正常系を一件、入力の誤りで trainer.InputError になることを一件ずつ確かめ、LEARN_OPS と OPS の両方に名前があることを確かめる。
# {"責務":{"test_assist_ops6":"四つの op を部品の関数の結果と、学習の要求の許可リスト（LEARN_OPS）と登録（OPS）の両方で確かめる"},
#  "処理":["各 op を正しい要求で呼び、結果の値を確かめる","各 op に入力の誤りを一件ずつ渡し、trainer.InputError になることを確かめる","LEARN_OPS と OPS の名前の一致を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops6  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402

# 学習データの作成の四つの op の名前
NAMES = ("utility_text_chunks", "utility_code_records", "utility_rule_pairs", "utility_translation_check")

# 正常系の要求（op の名前 → 要求）
NORMAL = {
    "utility_text_chunks": {
        "files": [{"name": "a.txt", "text": "abcdefghij"}],
        "max_chars": 4,
        "overlap": 1,
    },
    "utility_code_records": {
        "files": [{"path": "src/main.py", "text": "print(1)\n"}],
    },
    "utility_rule_pairs": {
        "rules": [{"rule": "丁寧語にする", "examples": [{"input": "行く", "output": "行きます"}]}],
    },
    "utility_translation_check": {
        "lines": ['{"src": "猫", "dst": "cat"}', "", '{"src": ""}'],
    },
}

# 入力の誤り（op の名前 → 誤った要求）。どれも trainer.InputError になる
BAD = {
    "utility_text_chunks": {"files": "a.txt"},
    "utility_code_records": {"files": [{"path": " ", "text": "x"}]},
    "utility_rule_pairs": {"rules": [{"rule": "r", "examples": []}]},
    "utility_translation_check": {"lines": "abc"},
}


# {"責務":{"Assist6Test":"学習データの作成の四つの op の正常系・入力の誤り・名前の登録を確かめる"}}
class Assist6Test(unittest.TestCase):

    # {"責務":{"test_normal_call":"各 op に正しい要求を渡すと、部品の結果の形になることを確かめる"},
    #  "処理":["文書の区間は三つになり、重なりの字が入ることを確かめる","コードの記録は言語とパスを持つことを確かめる","ルールの組は prompt と completion を持つことを確かめる","翻訳の検査は正しい行数と誤りの行番号を確かめる"],
    #  "引数":{},"戻り値":[]}
    def test_normal_call(self):
        chunks = assist_ops6.utility_text_chunks_op(NORMAL["utility_text_chunks"])
        self.assertEqual([c["text"] for c in chunks], ["abcd", "defg", "ghij"])
        self.assertEqual([c["index"] for c in chunks], [0, 1, 2])
        self.assertEqual(chunks[0]["source"], "a.txt")

        records = assist_ops6.utility_code_records_op(NORMAL["utility_code_records"])
        self.assertEqual(records[0]["path"], "src/main.py")
        self.assertEqual(records[0]["text"], "print(1)\n")
        self.assertIn("language", records[0])

        pairs = assist_ops6.utility_rule_pairs_op(NORMAL["utility_rule_pairs"])
        self.assertEqual(len(pairs), 1)
        self.assertTrue(pairs[0]["prompt"].startswith("ルール: 丁寧語にする"))
        self.assertIn("prompt", pairs[0])
        self.assertIn("completion", pairs[0])

        result = assist_ops6.utility_translation_check_op(NORMAL["utility_translation_check"])
        self.assertEqual(result["ok"], 1)
        self.assertEqual([e["line"] for e in result["errors"]], [2, 3])
        self.assertTrue(all(e["reason"] for e in result["errors"]))

    # {"責務":{"test_input_error_each":"各 op に入力の誤りを渡すと、trainer.InputError になることを確かめる"},
    #  "処理":["BAD の要求を op ごとに呼び、InputError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_input_error_each(self):
        for name in NAMES:
            with self.subTest(op=name):
                with self.assertRaises(trainer.InputError):
                    assist_ops6.OPS[name](BAD[name])

    # {"責務":{"test_registered":"四つの op が OPS と LEARN_OPS の両方にあることを確かめる"},
    #  "処理":["NAMES の各名前が assist_ops6.OPS と serve_main.LEARN_OPS にあるか確かめる"],"引数":{},"戻り値":[]}
    def test_registered(self):
        for name in NAMES:
            with self.subTest(op=name):
                self.assertIn(name, assist_ops6.OPS)
                self.assertIn(name, serve_main.LEARN_OPS)


if __name__ == "__main__":
    unittest.main()
