# 設計書の記述が、実装の名前と合っていることを確かめる（U201・U200）。古い「未着手」の記述が戻らないようにする。
# {"責務":{"module":"non-transformer-recipes の SSM の評価と、model-tasks の画像判断の記述が、実在する op と一致するかを検査する"}}
import os
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..")
TRAIN = os.path.join(ROOT, "core", "cmd", "mods", "train")


def _read(rel):
    # {"責務":{"_read":"リポジトリ内のテキストを読む"},"引数":{"rel":"リポジトリからの相対パス"},"戻り値":"本文"}
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


class DocConsistencyTest(unittest.TestCase):
    # {"責務":{"test_ssm_evaluation_is_described_as_implemented":"SSM の評価の記述が未着手でなく、実在する ssm_evaluate を指す"}}
    def test_ssm_evaluation_is_described_as_implemented(self):
        doc = _read("docs/design/non-transformer-recipes.md")
        self.assertNotIn("評価の口を別に設計します（未着手）", doc)
        self.assertIn("ssm_evaluate", doc)
        with open(os.path.join(TRAIN, "trainer.py"), encoding="utf-8") as f:
            self.assertIn('"ssm_evaluate"', f.read())

    # {"責務":{"test_image_judgment_reason_is_stated":"画像入力の判断が実装済みと書かれ、実在する op と一致し、img2txt（image_describe）との区別が書かれている"}}
    def test_image_judgment_reason_is_stated(self):
        doc = _read("docs/design/model-tasks.md")
        self.assertIn("画像入力の判断は実装済みで、未対応ではありません", doc)
        self.assertNotIn("画像入力の判断は未対応です", doc)
        with open(os.path.join(TRAIN, "trainer.py"), encoding="utf-8") as f:
            trainer = f.read()
        for op in ("judgment_image_train", "judgment_image_predict", "judgment_image_evaluate", "judgment_image_report"):
            self.assertIn('"%s"' % op, trainer)
            self.assertIn(op, doc)
        self.assertIn("image_describe", doc)


if __name__ == "__main__":
    unittest.main()
