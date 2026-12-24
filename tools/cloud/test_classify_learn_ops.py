#!/usr/bin/env python3
# classify_learn_ops.py の単体試験。実ファイルではなく小さな断片で確かめる。
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import classify_learn_ops as cl  # noqa: E402

FIXTURE = '''
LEARN_OPS = ("utility_unit", "train", "utility_model_card", "utility_model_card_md")  # 注釈 (括弧)
OTHER = ("x",)
'''


# {
#   "責務": "LEARN_OPS の解析を確かめる試験",
#   "処理": "断片から op を取り出し、件数と順番を確かめる",
#   "引数": {},
#   "戻り値": "なし（unittest の結果）",
#   "副作用": "なし",
#   "エラー": "解析が違えば失敗する",
#   "補足": "後ろのコメントや別のタプルを拾わないことも確かめる"
# }
class ParseLearnOpsTest(unittest.TestCase):
    def test_parse_returns_only_learn_ops_in_order(self):
        # LEARN_OPS の中身だけを順番どおり取り出す
        ops = cl.parse_learn_ops(FIXTURE)
        self.assertEqual(ops, ["utility_unit", "train", "utility_model_card", "utility_model_card_md"])


# {
#   "責務": "接頭辞の求め方を確かめる試験",
#   "処理": "utility_ 付き・無し・境界の名前で接頭辞を確かめる",
#   "引数": {},
#   "戻り値": "なし（unittest の結果）",
#   "副作用": "なし",
#   "エラー": "接頭辞が違えば失敗する",
#   "補足": "utility_model_card は model になる"
# }
class PrefixTest(unittest.TestCase):
    def test_prefix_is_segment_after_utility(self):
        # utility_ の直後の語を接頭辞にし、対象外は other にする
        self.assertEqual(cl.prefix_of("utility_model_card"), "model")
        self.assertEqual(cl.prefix_of("utility_unit"), "unit")
        self.assertEqual(cl.prefix_of("train"), "other")
        self.assertEqual(cl.prefix_of("utility_"), "other")


# {
#   "責務": "画面に出ている op を差し引く処理を確かめる試験",
#   "処理": "画面の断片に引用符付きで現れる op だけが除かれ、部分一致は除かれないことを確かめる",
#   "引数": {},
#   "戻り値": "なし（unittest の結果）",
#   "副作用": "なし",
#   "エラー": "差し引きが違えば失敗する",
#   "補足": "utility_unit が utility_unit_x の中に含まれても、一致とみなさない"
# }
class SubtractScreenedTest(unittest.TestCase):
    def test_subtract_uses_quoted_match_only(self):
        # 引用符付きで見つかった op だけを除く
        screen = ['{"utility_unit_x": 1}', "'train'"]
        ops = ["utility_unit", "train", "evaluate"]
        self.assertEqual(cl.subtract_screened(ops, screen), ["utility_unit", "evaluate"])


# {
#   "責務": "件数集計と出力の形を確かめる試験",
#   "処理": "未確認 op の件数の合計と、TSV の行数・列を確かめる",
#   "引数": {},
#   "戻り値": "なし（unittest の結果）",
#   "副作用": "なし",
#   "エラー": "出力の形が違えば失敗する",
#   "補足": "件数の合計は入力の件数と一致する"
# }
class RenderTest(unittest.TestCase):
    def test_render_counts_and_tsv(self):
        # 総数、接頭辞別件数、TSV の順に出ることを確かめる
        ops = ["utility_model_card", "utility_model_card_md", "utility_unit", "train"]
        counts = dict(cl.count_by_prefix(ops))
        self.assertEqual(sum(counts.values()), len(ops))
        self.assertEqual(counts, {"model": 2, "unit": 1, "other": 1})
        text = cl.render(ops)
        self.assertIn("total_unscreened\t4", text)
        self.assertIn("utility_unit\tunit", text)
        self.assertIn("train\tother", text)


if __name__ == "__main__":
    unittest.main()
