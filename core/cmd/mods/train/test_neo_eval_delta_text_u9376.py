import json
import os
import unittest

from neo_eval_delta_text_u9376 import neo_eval_delta_text_u9376


class NeoEvalDeltaTextU9376Test(unittest.TestCase):
    def test_正の差は加号を付ける(self):
        self.assertEqual(neo_eval_delta_text_u9376(1.25), "+1.2")

    def test_負の差は減号を付ける(self):
        self.assertEqual(neo_eval_delta_text_u9376(-3.0), "-3.0")

    def test_ゼロは正負の符号なしで表す(self):
        self.assertEqual(neo_eval_delta_text_u9376(0.0), "±0.0")

    def test_丸めて0になる負の値も符号なしで表す(self):
        self.assertEqual(neo_eval_delta_text_u9376(-0.04), "±0.0")

    def test_小数第2位で丸める(self):
        self.assertEqual(neo_eval_delta_text_u9376(12.36), "+12.4")

    def test_NaNはValueError(self):
        with self.assertRaises(ValueError):
            neo_eval_delta_text_u9376(float("nan"))

    def test_無限大はValueError(self):
        with self.assertRaises(ValueError):
            neo_eval_delta_text_u9376(float("inf"))

    def test_int_bool_strは型違いでTypeError(self):
        for bad in (1, True, "1.0", None):
            with self.assertRaises(TypeError):
                neo_eval_delta_text_u9376(bad)

    def test_JSON風コメントが読める(self):
        path = os.path.join(os.path.dirname(__file__), "neo_eval_delta_text_u9376.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0], "# 判断: 純粋関数。副作用なし。")
        comment = [ln for ln in lines if ln.startswith("# {")]
        self.assertEqual(len(comment), 1)
        data = json.loads(comment[0][2:])
        self.assertEqual(set(data), {"責務", "処理", "引数", "戻り値", "エラー"})


if __name__ == "__main__":
    unittest.main()
