# 合成処理の rule 段で reply が無い時の試験（U676）。reply が無い規則は止めずに次の段へ進むことを確かめる。
# {"責務":{"module":"run_composite の rule 段の両分岐（規則が一致しない・一致しても reply が無い）で、止めずに次の段へ進むことを確かめる"},
#  "処理":["キーワード規則と BM25 索引を作る","規則が一致しない場合に後段が動き、stopped_at が null になることを確かめる","規則が一致して reply が無い（または文字列でない）場合も後段が動くことを確かめる","後段を壊しておき、後段が実際に実行されたことを ValueError で確かめる"]}
import os
import tempfile
import unittest

import bm25
import composite
import rule_recipe

DOCS = ["the cat sat on the soft mat", "a dog barked at the mailman", "the engine of the red car started"]


# {"責務":{"_fixture":"キーワード規則（hello）と BM25 索引を一時フォルダに作る"},
#  "戻り値":"規則フォルダと索引フォルダ","副作用":"一時フォルダに成果物を書く"}
def _fixture():
    d = tempfile.mkdtemp()
    rule_dir = os.path.join(d, "rule")
    rule_recipe.rule_build({"kind": "keyword", "params": {"terms": ["hello"]}, "out_dir": rule_dir})
    txt = os.path.join(d, "docs.txt")
    with open(txt, "w", encoding="utf-8") as f:
        f.write("\n".join(DOCS) + "\n")
    idx = os.path.join(d, "bm25")
    bm25.bm25_build({"dataset": txt, "out_dir": idx})
    return rule_dir, idx


class CompositeRuleAbsentTest(unittest.TestCase):
    # {"責務":{"CompositeRuleAbsentTest":"reply が無い rule 段が後段を止めないことを確かめる"}}

    def test_rule_not_matched_moves_to_next_stage(self):
        rule_dir, idx = _fixture()
        spec = {"stages": [
            {"kind": "rule", "model_dir": rule_dir, "reply": "こんにちは"},
            {"kind": "bm25", "index_dir": idx, "k": 2},
            {"kind": "template", "template": "A={top}"},
        ]}
        out = composite.run_composite(spec, "car engine")
        self.assertIsNone(out["stopped_at"])
        self.assertEqual(out["text"], "A=the engine of the red car started")
        self.assertTrue(out["candidates"])

    def test_matched_rule_without_reply_moves_to_next_stage(self):
        # 規則が一致しても reply が無いので、止めずに後段へ進む
        rule_dir, idx = _fixture()
        spec = {"stages": [
            {"kind": "rule", "model_dir": rule_dir},
            {"kind": "bm25", "index_dir": idx, "k": 2},
            {"kind": "template", "template": "A={top}"},
        ]}
        out = composite.run_composite(spec, "hello car engine")
        self.assertIsNone(out["stopped_at"])
        self.assertEqual(out["text"], "A=the engine of the red car started")
        self.assertTrue(out["candidates"])

    def test_matched_rule_with_non_string_reply_moves_on(self):
        rule_dir, idx = _fixture()
        spec = {"stages": [
            {"kind": "rule", "model_dir": rule_dir, "reply": 3},
            {"kind": "bm25", "index_dir": idx, "k": 1},
        ]}
        out = composite.run_composite(spec, "hello car engine")
        self.assertIsNone(out["stopped_at"])
        self.assertEqual(len(out["candidates"]), 1)

    def test_later_stage_really_runs_when_rule_has_no_reply(self):
        # 後段の索引を存在しないフォルダにすると、後段が実行された時だけ ValueError になる
        rule_dir, _ = _fixture()
        spec = {"stages": [
            {"kind": "rule", "model_dir": rule_dir},
            {"kind": "bm25", "index_dir": "/nonexistent-index-dir-x"},
        ]}
        with self.assertRaises(ValueError):
            composite.run_composite(spec, "hello there")


if __name__ == "__main__":
    unittest.main()
