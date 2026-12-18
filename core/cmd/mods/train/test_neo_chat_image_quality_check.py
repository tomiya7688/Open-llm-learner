# neo_chat_image_quality_check（U9315）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"neo_chat_image_quality_check の許容判定と型違いの拒否を試験する"}
import unittest

from neo_chat_image_quality_check import neo_chat_image_quality_check


class NeoChatImageQualityCheckTest(unittest.TestCase):
    # {"責務":{"NeoChatImageQualityCheckTest":"許容値の判定と型違いの拒否を試験する"}}

    # 試験名: low・medium・high は ok になる
    def test_allowed_values_are_ok(self):
        for quality in ("low", "medium", "high"):
            self.assertEqual(neo_chat_image_quality_check(quality), {"ok": True, "problems": []})

    # 試験名: 他の文字列は problems に入る
    def test_other_values_report_problem(self):
        result = neo_chat_image_quality_check("ultra")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 試験名: str 以外は型エラーにする
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_quality_check(1)


if __name__ == "__main__":
    unittest.main()
