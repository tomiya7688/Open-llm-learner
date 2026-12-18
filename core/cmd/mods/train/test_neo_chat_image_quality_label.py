# neo_chat_image_quality_label（U9314）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"neo_chat_image_quality_label の表示名と拒否する入力を試験する"}
import unittest

from neo_chat_image_quality_label import neo_chat_image_quality_label


class NeoChatImageQualityLabelTest(unittest.TestCase):
    # {"責務":{"NeoChatImageQualityLabelTest":"品質ごとの表示名と拒否する入力を試験する"}}

    # 試験名: low・medium・high を表示名に変える
    def test_maps_each_quality(self):
        self.assertEqual(neo_chat_image_quality_label("low"), "低")
        self.assertEqual(neo_chat_image_quality_label("medium"), "中")
        self.assertEqual(neo_chat_image_quality_label("high"), "高")

    # 試験名: 他の文字列は値エラーにする
    def test_unknown_quality_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_quality_label("ultra")

    # 試験名: str 以外は型エラーにする
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_quality_label(None)


if __name__ == "__main__":
    unittest.main()
