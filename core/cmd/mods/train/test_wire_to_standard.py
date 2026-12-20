"""wire_to_standard.run の試験。"""

import copy
import unittest

from dialect import to_standard
from wire_to_standard import run


# 試験用の入力。region は対応表にある地域を使う
SAMPLE_TEXT = "これは本当にええ話や"
SAMPLE_REGION = "kansai"


# {"責務":"wire_to_standard.run の正常系と異常系を確かめる",
#  "処理":["正常系で戻り値が to_standard の結果と一致するかを見る","異常系で例外の型を見る","入力の dict が変わらないかを見る"],
#  "引数":"なし（unittest から呼ばれる）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"試験が失敗すると AssertionError を出す",
#  "補足":["region は kansai を使う"]}
class WireToStandardTest(unittest.TestCase):
    # 正常な入力で、戻り値が to_standard の結果と一致することを確かめる
    def test_returns_same_as_to_standard(self):
        params = {"text": SAMPLE_TEXT, "region": SAMPLE_REGION}
        expected = {"standard": to_standard(SAMPLE_TEXT, SAMPLE_REGION)}
        self.assertEqual(run(params), expected)

    # dict でない入力では TypeError になることを確かめる
    def test_non_dict_raises_type_error(self):
        for bad in ["text", None, ["text", "kansai"], 123]:
            with self.subTest(params=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # キーが欠けていると ValueError になることを確かめる
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"text": SAMPLE_TEXT})
        with self.assertRaises(ValueError):
            run({"region": SAMPLE_REGION})
        with self.assertRaises(ValueError):
            run({})

    # run が入力の dict を変更しないことを確かめる
    def test_params_not_modified(self):
        params = {"text": SAMPLE_TEXT, "region": SAMPLE_REGION, "extra": 1}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
