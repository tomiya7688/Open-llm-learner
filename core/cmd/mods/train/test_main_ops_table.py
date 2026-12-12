#!/usr/bin/env python3
# Go の op 表（main.go）と trainer.OPS の対応の試験（U717）。実 Go の実行は含まない（Go 側は op_entry_reject_test.go）。
# {"責務":{"MainOpsTableTest":"main.go に登録した op がすべて trainer.OPS にあり、U717 の 6 op が登録されていることを確かめる"},
#  "処理":["main.go から handler(\"...\") の op 名を正規表現で拾う","trainer.OPS に無い名前が無いことを確かめる","6 op が表にあることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"main.go を読むだけ"}}
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

NEW_OPS = ["regrowth", "embed_build", "embed_search", "composite_run", "seq2seq_train", "seq2seq_generate"]


class MainOpsTableTest(unittest.TestCase):
    # {"責務":{"test_go_ops_exist_in_trainer":"Go の表の op が Python 側に存在し、新しい 6 op が登録済み"},"引数":[],"戻り値":[]}
    def test_go_ops_exist_in_trainer(self):
        src = (Path(__file__).resolve().parent / "main.go").read_text(encoding="utf-8")
        ops = set(re.findall(r'handler\("([a-z0-9_]+)"\)', src))
        main_ops = ops - {"op"}
        missing = [o for o in main_ops if o not in trainer.OPS and o not in ("train", "generate", "evaluate", "export", "export_gguf")]
        self.assertEqual(missing, [])
        for op in NEW_OPS:
            self.assertIn(op, main_ops)
            self.assertIn(op, trainer.OPS)


if __name__ == "__main__":
    unittest.main()
