# op_ir_check.check_ir の試験（unittest。標準ライブラリだけで動く）。
# {"責務":{"module":"check_ir の正常系・順序・未定義入力・重複 output・shape・型エラーを試験する"},
#  "処理":["正常な列は ok になること","順序が逆なら不正になること","未定義の入力は外部入力として扱われること","重複 output・shape 不正・型エラーは errors に入ること","ops が list でなければ ValueError になること"],
#  "補足":"試験ごとに独立した op の列を作り、引数を共有しない。"}
import unittest

from op_ir_check import check_ir


# {"責務":{"_op":"試験用の op の dict を作る"},
#  "処理":["与えられた値で dict を組み立てる"],
#  "引数":{"name":"演算名","inputs":"入力名の list","output":"出力名","shape":"形（int の list）"},
#  "戻り値":{"dict":"op の dict"},
#  "副作用":"なし",
#  "エラー":"なし"}
def _op(name, inputs, output, shape=(2, 3)):
    return {"name": name, "inputs": list(inputs), "output": output, "shape": list(shape)}


class CheckIrTest(unittest.TestCase):
    # 正常な列（外部入力 x から順に出力を作る）は ok になり、errors は空であること
    def test_valid_sequence_is_ok(self):
        ops = [
            _op("matmul", ["x", "w"], "h"),
            _op("relu", ["h"], "y"),
        ]
        result = check_ir(ops)
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], [])

    # 順序が逆（後ろの output を前の op が入力にしている）は不正になること
    def test_reversed_order_is_error(self):
        ops = [
            _op("relu", ["h"], "y"),
            _op("matmul", ["x", "w"], "h"),
        ]
        result = check_ir(ops)
        self.assertFalse(result["ok"])
        self.assertTrue(any("順序" in e for e in result["errors"]))

    # 一度も output になっていない名前は外部入力として扱い、不正にしないこと
    def test_undefined_input_is_external(self):
        ops = [_op("add", ["x", "bias"], "y")]
        result = check_ir(ops)
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], [])

    # 同じ output 名が 2 回出たら重複として不正になること
    def test_duplicate_output_is_error(self):
        ops = [
            _op("a", ["x"], "h"),
            _op("b", ["h"], "h"),
        ]
        result = check_ir(ops)
        self.assertFalse(result["ok"])
        self.assertTrue(any("重複" in e for e in result["errors"]))

    # shape に 0 以下の数・bool・int 以外が含まれていれば不正になること
    def test_invalid_shape_is_error(self):
        for bad_shape in ([0, 3], [-1], [2, 2.5], [True, 3], "2x3"):
            with self.subTest(shape=bad_shape):
                ops = [{"name": "a", "inputs": ["x"], "output": "y", "shape": bad_shape}]
                result = check_ir(ops)
                self.assertFalse(result["ok"])
                self.assertTrue(any("shape" in e for e in result["errors"]))

    # name・output・inputs の型が不正なら errors に入り、ok は False になること
    def test_type_errors_are_reported(self):
        ops = [
            {"name": "", "inputs": "x", "output": None, "shape": [2]},
            {"name": "b", "inputs": [1], "output": "y", "shape": [2]},
            "not a dict",
        ]
        result = check_ir(ops)
        self.assertFalse(result["ok"])
        self.assertTrue(any("name" in e for e in result["errors"]))
        self.assertTrue(any("output" in e for e in result["errors"]))
        self.assertTrue(any("inputs" in e for e in result["errors"]))
        self.assertTrue(any("辞書" in e for e in result["errors"]))

    # ops が list でなければ ValueError を出すこと
    def test_non_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_ir({"name": "a"})
        with self.assertRaises(ValueError):
            check_ir(None)


if __name__ == "__main__":
    unittest.main()
