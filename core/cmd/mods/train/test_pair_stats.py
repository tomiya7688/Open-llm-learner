# pair_stats（対訳データの統計）と、その op（utility_pair_stats）の試験。標準ライブラリの unittest だけを使う。
# 空の入力、通常の入力、空文字列の件数、不正入力の ValueError、op の呼び出しを確かめる。
# {"責務":{"test_pair_stats":"対訳の統計の部品と op を、空・通常・空の組・不正入力の各場合で試験する"},
#  "処理":["部品を直接呼び、戻り値の辞書を確かめる","不正な入力を一件ずつ渡し、ValueError になることを確かめる","op を呼び、部品と同じ結果と trainer.InputError を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops9  # noqa: E402
import pair_stats  # noqa: E402
import trainer  # noqa: E402


# PairStatsTest
# {"責務":"pair_stats の正常系・空・空の組の件数・不正入力、op の呼び出しを検査する","処理":"各テストが入力を組み、戻り値または例外を確かめる","副作用":"なし","補足":"実行は cd core/cmd/mods/train && python3 -m unittest test_pair_stats -q。"}
class PairStatsTest(unittest.TestCase):

    # 組が無い入力は件数 0 で、平均は 0.0、空の件数も 0 になることを確かめる。
    def test_empty_input(self):
        self.assertEqual(
            pair_stats.pair_stats([]),
            {"count": 0, "avg_src_len": 0.0, "avg_tgt_len": 0.0, "empty_count": 0},
        )
        self.assertEqual(pair_stats.pair_stats(())["count"], 0)

    # 通常の入力で、件数と文字数の平均が正しく求まることを確かめる（list と tuple の両方）。
    def test_normal_input(self):
        result = pair_stats.pair_stats([("猫", "cat"), ("犬が好き", "I like dogs")])
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["avg_src_len"], (1 + 4) / 2)
        self.assertEqual(result["avg_tgt_len"], (3 + 11) / 2)
        self.assertEqual(result["empty_count"], 0)
        tuple_result = pair_stats.pair_stats((["猫", "cat"], ("犬", "dog")))
        self.assertEqual(tuple_result["count"], 2)
        self.assertEqual(tuple_result["avg_src_len"], 1.0)

    # 原文か訳文の片方でも空（空白だけを含む）の組を数え、両方空の組は一件として数えることを確かめる。
    def test_empty_strings_are_counted(self):
        result = pair_stats.pair_stats([("a", ""), ("", "b"), ("", ""), ("c", "   "), ("d", "e")])
        self.assertEqual(result["count"], 5)
        self.assertEqual(result["empty_count"], 4)
        self.assertEqual(result["avg_src_len"], (1 + 0 + 0 + 1 + 1) / 5)
        self.assertEqual(result["avg_tgt_len"], (1 + 0 + 0 + 3 + 1) / 5)

    # 列でない入力、組の形が誤った入力、要素が文字列でない入力が ValueError になることを確かめる。
    def test_invalid_input_raises_value_error(self):
        bad_inputs = [
            "猫",
            None,
            {"a": "b"},
            [("a", "b", "c")],
            [("a",)],
            ["ab"],
            [(1, "b")],
            [("a", None)],
        ]
        for bad in bad_inputs:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    pair_stats.pair_stats(bad)

    # op が部品と同じ結果を返すことを確かめる。
    def test_op_returns_same_as_function(self):
        pairs = [["猫", "cat"], ["", "x"]]
        result = assist_ops9.utility_pair_stats_op({"pairs": pairs})
        self.assertEqual(result, pair_stats.pair_stats(pairs))
        self.assertEqual(result["empty_count"], 1)

    # op が空の列でも 0 件の結果を返すことを確かめる。
    def test_op_empty_list(self):
        self.assertEqual(
            assist_ops9.utility_pair_stats_op({"pairs": []}),
            {"count": 0, "avg_src_len": 0.0, "avg_tgt_len": 0.0, "empty_count": 0},
        )

    # op の不正入力（pairs が無い、列でない、組の形が誤り）が trainer.InputError になることを確かめる。
    def test_op_rejects_bad_input(self):
        bad_requests = [
            {},
            {"pairs": "猫"},
            {"pairs": [["a"]]},
            {"pairs": [[1, "b"]]},
        ]
        for req in bad_requests:
            with self.subTest(req=req):
                with self.assertRaises(trainer.InputError):
                    assist_ops9.utility_pair_stats_op(req)

    # op の名前が OPS に登録され、serve_main と同じ登録の形で trainer.OPS から呼べることを確かめる。
    def test_op_is_registered(self):
        self.assertIn("utility_pair_stats", assist_ops9.OPS)
        trainer.OPS.setdefault("utility_pair_stats", assist_ops9.OPS["utility_pair_stats"])
        self.assertIs(trainer.OPS["utility_pair_stats"], assist_ops9.OPS["utility_pair_stats"])


if __name__ == "__main__":
    unittest.main()
