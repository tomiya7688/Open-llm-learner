import unittest

from neo_ckpt_step_parse import neo_ckpt_step_parse


class NeoCkptStepParseTest(unittest.TestCase):
    # 正常系: 形式に合う名前から step 番号を取り出すことを確認する

    def test_parses_step_number(self):
        self.assertEqual(neo_ckpt_step_parse("ckpt-120"), 120)
        self.assertEqual(neo_ckpt_step_parse("ckpt-0"), 0)
        self.assertEqual(neo_ckpt_step_parse("ckpt-999999999"), 999999999)

    # 拒否系: 形式違いと型違いを確認する

    def test_rejects_wrong_format(self):
        for name in ["ckpt-", "ckpt-1234567890", "ckpt-12a", "ckpt-１２", " ckpt-1", "step-1", "ckpt-1 "]:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    neo_ckpt_step_parse(name)

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_ckpt_step_parse(120)


if __name__ == "__main__":
    unittest.main()
