# neo_agent_step_text（U9194）の試験。標準ライブラリの unittest だけを使う。
# {"責務": "手数の表示文字列の正常系・境界・型エラーを試験する"}
import unittest

from neo_agent_step_text import neo_agent_step_text


class NeoAgentStepTextTest(unittest.TestCase):
    # {"責務": {"NeoAgentStepTextTest": "手数の表示文字列と拒否する入力を試験する"}}

    # 試験名: 「N/M 手目」の形になる
    def test_formats_step_text(self):
        # 手数 2、上限 5 は「2/5 手目」
        self.assertEqual(neo_agent_step_text(2, 5), "2/5 手目")

    # 試験名: 手数 0 と手数が上限に等しい場合の境界
    def test_boundaries(self):
        # 0 は「0/1 手目」、上限と等しい場合は「1/1 手目」
        self.assertEqual(neo_agent_step_text(0, 1), "0/1 手目")
        self.assertEqual(neo_agent_step_text(1, 1), "1/1 手目")

    # 試験名: 手数が上限を超えると ValueError
    def test_over_limit_raises_value_error(self):
        # 手数が上限を一つ超えた場合は ValueError
        with self.assertRaises(ValueError):
            neo_agent_step_text(6, 5)

    # 試験名: 手数が負、上限が 0 は ValueError
    def test_invalid_range_raises_value_error(self):
        # 負の手数と上限 0 は ValueError
        with self.assertRaises(ValueError):
            neo_agent_step_text(-1, 5)
        with self.assertRaises(ValueError):
            neo_agent_step_text(0, 0)

    # 試験名: 型が違う・bool は TypeError
    def test_wrong_type_raises_type_error(self):
        # str、float、bool は TypeError
        with self.assertRaises(TypeError):
            neo_agent_step_text("2", 5)
        with self.assertRaises(TypeError):
            neo_agent_step_text(2, 5.0)
        with self.assertRaises(TypeError):
            neo_agent_step_text(True, 5)


if __name__ == "__main__":
    unittest.main()
