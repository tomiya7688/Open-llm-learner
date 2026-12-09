# 判断 Task の SSM 版の試験（U192）。ラベルごとの SSM で学習・予測・評価が往復し、結びつきの無い成果物と誤りを拒否する。
# {"責務":{"module":"ssm_label の学習・予測・評価と、task.json の結びつき・語彙の拒否を確かめる"},
#  "処理":["ラベル付きの行を一時フォルダに作る","学習し、予測と評価が有効な値を返すことを確かめる","結びつきの無い成果物・別の Runtime の成果物・1 文字の文・1 ラベルのデータを拒否する"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import json
import os
import tempfile
import unittest

import ngram_label
import ssm
import ssm_label

ROWS = [
    "sports\tthe team scored a goal in the match",
    "sports\tthe player won the match with a late goal",
    "cooking\tadd salt and oil to the hot pan",
    "cooking\tchop the onion and stir it in the pan",
]
SMALL = {"dim": 4, "epochs": 1, "lr": 0.05, "seed": 0}


class SsmLabelTest(unittest.TestCase):
    # 二つのラベルの小さなデータで、往復と拒否を確かめる

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.data = os.path.join(cls.tmp.name, "rows.txt")
        with open(cls.data, "w", encoding="utf-8") as f:
            f.write("\n".join(ROWS) + "\n")
        cls.out = os.path.join(cls.tmp.name, "ssm_lab")
        cls.res = ssm_label.ssm_label_train(dict(SMALL, dataset=cls.data, out_dir=cls.out))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_train_binds_task(self):
        # 学習の成果物に task.json が置かれ、Runtime が ssm-label になる
        with open(os.path.join(self.out, "task.json"), encoding="utf-8") as f:
            doc = json.load(f)
        self.assertEqual(doc["runtime"], "ssm-label")
        self.assertEqual(self.res["labels"], 2)

    def test_predict_returns_known_label_and_probability(self):
        # 予測は学習したラベルのどれかを返し、確率は 0 より大きく 1 以下
        res = ssm_label.ssm_label_predict({"model_dir": self.out, "text": "the team won the match"})
        self.assertIn(res["label"], {"sports", "cooking"})
        self.assertTrue(0 < res["probability"] <= 1)

    def test_evaluate_returns_accuracy_in_range(self):
        # 評価は正解率と行数を返し、正解率は 0 から 1 の間
        res = ssm_label.ssm_label_evaluate({"model_dir": self.out, "dataset": self.data})
        self.assertEqual(res["rows"], len(ROWS))
        self.assertTrue(0 <= res["accuracy"] <= 1)

    def test_unknown_character_is_scored_not_refused(self):
        # 学習データに無い文字を含む文も、固定の費用として予測できる（拒否しない）
        res = ssm_label.ssm_label_predict({"model_dir": self.out, "text": "goal 漢字"})
        self.assertIn(res["label"], {"sports", "cooking"})

    def test_text_shorter_than_two_is_refused(self):
        # 一文字の文は、次の文字を予測できないため拒否する
        with self.assertRaises(ValueError):
            ssm_label.ssm_label_predict({"model_dir": self.out, "text": "a"})

    def test_plain_ssm_artifact_is_refused(self):
        # task.json の無い SSM の成果物は判断として使えない
        plain = os.path.join(self.tmp.name, "plain")
        ssm.ssm_train(dict(SMALL, dataset=self.data, out_dir=plain))
        with self.assertRaises(ValueError):
            ssm_label.ssm_label_predict({"model_dir": plain, "text": "goal"})

    def test_artifact_bound_to_other_runtime_is_refused(self):
        # N-gram の判断の成果物を、SSM の判断として使うと拒否する
        other = os.path.join(self.tmp.name, "ng")
        ngram_label.ngram_label_train({"dataset": self.data, "out_dir": other, "order": 3, "k": 0.1})
        with self.assertRaises(ValueError) as cm:
            ssm_label.ssm_label_evaluate({"model_dir": other, "dataset": self.data})
        self.assertIn("ssm-label", str(cm.exception))

    def test_one_label_dataset_is_refused(self):
        # ラベルが 1 種類だけのデータは判断の学習として拒否する
        one = os.path.join(self.tmp.name, "one.txt")
        with open(one, "w", encoding="utf-8") as f:
            f.write("sports\tthe team scored\nsports\tthe player won\n")
        with self.assertRaises(ValueError):
            ssm_label.ssm_label_train(dict(SMALL, dataset=one, out_dir=os.path.join(self.tmp.name, "x")))


if __name__ == "__main__":
    unittest.main()
