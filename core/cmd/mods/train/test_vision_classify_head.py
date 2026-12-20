# 分類ヘッドの選択と検査（vision_classify_head.py）の試験。
# {"責務":{"module":"4 種類のヘッドの正常系と、クラス数・未知のヘッドの異常系を確かめる"},
#  "処理":["正常系: softmax・sigmoid・margin・knn の設定を確かめる","異常系: クラス数 1、未知のヘッド、knn の例の数 0 を確かめる"]}
import unittest

from vision_classify_head import vision_classify_head_config


class VisionClassifyHeadTest(unittest.TestCase):
    # {"責務":{"test_softmax":"softmax の設定と検査結果を確かめる"},
    #  "処理":["クラス数 10、次元 768 で設定を求める","損失関数と出力の方式、検査結果を比べる"]}
    def test_softmax(self):
        result = vision_classify_head_config("softmax", num_classes=10, dim=768)
        self.assertEqual(result["loss"], "cross_entropy")
        self.assertEqual(result["output"], "softmax")
        self.assertEqual(result["num_classes"], 10)
        self.assertEqual(result["dim"], 768)
        self.assertEqual(result["checks"], ["dim>=1", "num_classes>=2"])

    # {"責務":{"test_sigmoid":"sigmoid の設定と検査結果を確かめる"},
    #  "処理":["クラス数 5、次元 384 で設定を求める","損失関数と出力の方式を比べる"]}
    def test_sigmoid(self):
        result = vision_classify_head_config("sigmoid", num_classes=5, dim=384)
        self.assertEqual(result["loss"], "binary_cross_entropy")
        self.assertEqual(result["output"], "sigmoid")
        self.assertEqual(result["num_classes"], 5)

    # {"責務":{"test_margin":"角度マージンの設定と検査結果を確かめる"},
    #  "処理":["クラス数 100、次元 512 で設定を求める","損失関数と出力の方式を比べる"]}
    def test_margin(self):
        result = vision_classify_head_config("margin", num_classes=100, dim=512)
        self.assertEqual(result["loss"], "arcface_margin")
        self.assertEqual(result["output"], "cosine")
        self.assertEqual(result["num_classes"], 100)

    # {"責務":{"test_knn":"kNN の設定と検査結果を確かめる"},
    #  "処理":["保存する例の数 20、次元 256 で設定を求める","損失関数が None、検査が例の数の条件になることを比べる"]}
    def test_knn(self):
        result = vision_classify_head_config("knn", num_classes=0, dim=256, num_examples=20)
        self.assertIsNone(result["loss"])
        self.assertEqual(result["output"], "nearest_neighbor")
        self.assertEqual(result["num_examples"], 20)
        self.assertEqual(result["checks"], ["dim>=1", "num_examples>=1"])

    # {"責務":{"test_one_class_rejected":"クラス数 1 の分類ヘッドが ValueError になることを確かめる"},
    #  "処理":["クラス数 1 で softmax・sigmoid・margin を求め、ValueError を確かめる"]}
    def test_one_class_rejected(self):
        for head in ("softmax", "sigmoid", "margin"):
            with self.subTest(head=head):
                with self.assertRaises(ValueError):
                    vision_classify_head_config(head, num_classes=1, dim=64)

    # {"責務":{"test_unknown_head_rejected":"未知のヘッドが ValueError になることを確かめる"},
    #  "処理":["存在しないヘッド名で設定を求め、ValueError を確かめる"]}
    def test_unknown_head_rejected(self):
        with self.assertRaises(ValueError):
            vision_classify_head_config("arcface_v2", num_classes=10, dim=64)


if __name__ == "__main__":
    unittest.main()
