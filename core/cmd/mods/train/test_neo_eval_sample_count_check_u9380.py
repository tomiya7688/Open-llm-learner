import json
import os
import unittest

from neo_eval_sample_count_check_u9380 import neo_eval_sample_count_check_u9380


class NeoEvalSampleCountCheckU9380Test(unittest.TestCase):
    def test_0は評価なし(self):
        self.assertEqual(neo_eval_sample_count_check_u9380(0), "評価なし")

    def test_1以上は評価N件(self):
        self.assertEqual(neo_eval_sample_count_check_u9380(1), "評価 1 件")
        self.assertEqual(neo_eval_sample_count_check_u9380(120), "評価 120 件")

    def test_負の件数はValueError(self):
        with self.assertRaises(ValueError):
            neo_eval_sample_count_check_u9380(-1)

    def test_非intはTypeError(self):
        for bad in (1.0, "1", None, True):
            with self.assertRaises(TypeError):
                neo_eval_sample_count_check_u9380(bad)

    def test_JSON風コメントが読める(self):
        path = os.path.join(os.path.dirname(__file__), "neo_eval_sample_count_check_u9380.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0], "# 判断: 純粋関数。副作用なし。")
        comment = [ln for ln in lines if ln.startswith("# {")]
        self.assertEqual(len(comment), 1)
        data = json.loads(comment[0][2:])
        self.assertEqual(set(data), {"責務", "処理", "引数", "戻り値", "エラー"})


if __name__ == "__main__":
    unittest.main()
