# 画像のクラス名の検査（vision_label_check.check_labels）と、その op（utility_label_check）の試験。標準ライブラリの unittest だけを使う。
# 空・重複・長すぎる名前・空白だけの名前・不正な型と上限、op の呼び出しと登録を確かめる。
# {"責務":{"test_vision_label_check":"クラス名の検査の部品と op を、空・重複・長さ・空白・不正入力の各場合で試験する"},
#  "処理":["部品を直接呼び、問題の文の列を確かめる","不正な入力を一件ずつ渡し、ValueError になることを確かめる","op を呼び、部品と同じ結果と trainer.InputError を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops9  # noqa: E402
import trainer  # noqa: E402
import vision_label_check  # noqa: E402


# VisionLabelCheckTest
# {"責務":"check_labels の正常系・空・重複・長さ・空白・不正入力、op の呼び出しを検査する","処理":"各テストが入力を組み、戻り値または例外を確かめる","副作用":"なし","補足":"実行は cd core/cmd/mods/train && python3 -m unittest test_vision_label_check -q。"}
class VisionLabelCheckTest(unittest.TestCase):

    # 問題の無い名前の一覧は空の列になることを確かめる。空の一覧も問題なし。
    def test_no_problem(self):
        self.assertEqual(vision_label_check.check_labels(["cat", "dog"]), [])
        self.assertEqual(vision_label_check.check_labels([]), [])

    # 空文字列の名前が「空」の問題として、その番号と共に返ることを確かめる。
    def test_empty_name(self):
        problems = vision_label_check.check_labels(["cat", ""])
        self.assertEqual(problems, ["1番目: 名前が空です"])

    # 空白だけの名前も空として扱われ、前後に空白があるだけの名前は問題にならないことを確かめる。
    def test_whitespace(self):
        self.assertEqual(vision_label_check.check_labels(["  ", "\t"]), ["0番目: 名前が空です", "1番目: 名前が空です"])
        self.assertEqual(vision_label_check.check_labels([" cat "]), [])

    # 同じ名前の二度目以降が重複として返ることを確かめる。空の名前は重複にしない。
    def test_duplicate(self):
        problems = vision_label_check.check_labels(["cat", "dog", "cat", "cat"])
        self.assertEqual(
            problems,
            ["2番目: 名前が重複しています（cat）", "3番目: 名前が重複しています（cat）"],
        )
        # 空の名前は空の問題だけになり、重複の問題にはならないことを確かめる
        self.assertEqual(vision_label_check.check_labels(["", ""]), ["0番目: 名前が空です", "1番目: 名前が空です"])

    # 既定の上限 64 文字を超える名前が問題になり、ちょうど 64 文字は問題にならないことを確かめる。
    def test_too_long_default(self):
        ok_name = "a" * 64
        ng_name = "a" * 65
        self.assertEqual(vision_label_check.check_labels([ok_name]), [])
        self.assertEqual(vision_label_check.check_labels([ng_name]), ["0番目: 名前が 64 文字を超えています"])

    # max_len を指定した時は、その長さを基準にすることを確かめる。
    def test_too_long_custom(self):
        self.assertEqual(vision_label_check.check_labels(["abc"], max_len=3), [])
        self.assertEqual(vision_label_check.check_labels(["abcd"], max_len=3), ["0番目: 名前が 3 文字を超えています"])

    # 不正な型の labels（list でない・要素が str でない）が ValueError になることを確かめる。
    def test_rejects_bad_labels(self):
        bad_inputs = [("cat",), "cat", None, ["cat", 1], [None], [b"cat"]]
        for labels in bad_inputs:
            with self.subTest(labels=labels):
                with self.assertRaises(ValueError):
                    vision_label_check.check_labels(labels)

    # max_len が 1 より小さい・int でない・bool の時に ValueError になることを確かめる。
    def test_rejects_bad_max_len(self):
        for max_len in [0, -1, 1.5, "64", None, True]:
            with self.subTest(max_len=max_len):
                with self.assertRaises(ValueError):
                    vision_label_check.check_labels(["cat"], max_len=max_len)

    # op が部品と同じ結果を返し、省略時の上限は 64 であることを確かめる。
    def test_op_matches_function(self):
        labels = ["cat", "cat", "x" * 65]
        result = assist_ops9.utility_label_check_op({"labels": labels})
        self.assertEqual(result, {"problems": vision_label_check.check_labels(labels)})
        self.assertEqual(
            assist_ops9.utility_label_check_op({"labels": ["x" * 3], "max_len": 2}),
            {"problems": ["0番目: 名前が 2 文字を超えています"]},
        )
        self.assertEqual(assist_ops9.utility_label_check_op({"labels": []}), {"problems": []})

    # op の不正入力が trainer.InputError になることを確かめる。
    def test_op_rejects_bad_input(self):
        bad_requests = [
            {},
            {"labels": "cat"},
            {"labels": [1]},
            {"labels": ["cat"], "max_len": 0},
            {"labels": ["cat"], "max_len": "64"},
        ]
        for req in bad_requests:
            with self.subTest(req=req):
                with self.assertRaises(trainer.InputError):
                    assist_ops9.utility_label_check_op(req)

    # 名前が OPS に登録され、trainer.OPS に serve_main と同じ形（setdefault）で入って呼べることを確かめる。
    def test_name_is_registered(self):
        self.assertIn("utility_label_check", assist_ops9.OPS)
        trainer.OPS.setdefault("utility_label_check", assist_ops9.OPS["utility_label_check"])
        self.assertIs(trainer.OPS["utility_label_check"], assist_ops9.OPS["utility_label_check"])


if __name__ == "__main__":
    unittest.main()
