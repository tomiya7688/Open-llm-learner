"""wire_img2txt_check.run の単体試験。

img2txt_generate は本物を使わず、sys.modules に偽のモジュールを差して置き換える（学習済みモデルも通信も使わない）。
確かめること: 正常系（偽の関数へ検査済みの値が渡り、戻り値がそのまま返る）、型の誤り、範囲の誤り、params が変化しないこと、
および assist_ops_image が操作の名前で登録されていること。
"""

import copy
import sys
import types
import unittest

# 偽の img2txt モジュール。呼ばれた要求を記録し、固定の戻り値を返す（本物のモデルは読まない）
_FAKE = types.ModuleType("img2txt")
_FAKE.calls = []


# {"責務":{"_fake_generate":"偽の img2txt_generate。要求を記録し、固定の戻り値を返す"},"処理":["要求の辞書を calls に追加する","固定の説明文を含む辞書を返す"],"引数":{"req":"呼び出し側の要求の辞書"},"戻り値":{"text":"試験用の固定の文字列"},"副作用":{"記録":"_FAKE.calls に要求を追加する"},"エラー":"なし"}
def _fake_generate(req):
    # 試験用の戻り値。実際の説明文ではない
    _FAKE.calls.append(req)
    return {"text": "試験用の固定の文字列"}


_FAKE.img2txt_generate = _fake_generate
sys.modules["img2txt"] = _FAKE

from wire_img2txt_check import OP_NAME, run  # noqa: E402 - 偽の img2txt を差した後に読む

# 正常系で使う 4×4 の濃淡の画像（パッチ 1 つ分の大きさの倍数）
GRID = [[0, 0, 0, 0], [0, 255, 255, 0], [0, 255, 255, 0], [0, 0, 0, 0]]


class WireImg2txtCheckTest(unittest.TestCase):
    # {"責務":{"setUp":"試験の前に、偽の記録を空にし、正常系の要求を用意する。"},"引数":{"self":"unittest の試験の対象"},"戻り値":{"型":"なし","内容":"試験の合否は assert で表す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験の失敗は AssertionError"}
    def setUp(self):
        _FAKE.calls.clear()
        self.params = {"model_dir": "/models/img2txt", "pixels": copy.deepcopy(GRID), "max_new_tokens": 8}

    # {"責務":{"test_op_name":"操作の名前が定数どおりであることを確かめる。"},"引数":{"self":"unittest の試験の対象"},"戻り値":{"型":"なし","内容":"試験の合否は assert で表す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験の失敗は AssertionError"}
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_img2txt_op")

    # {"責務":{"test_valid_request_calls_generate":"正常系: 検査を通った値が偽の関数へ渡り、戻り値がそのまま返ることを確かめる。"},"引数":{"self":"unittest の試験の対象"},"戻り値":{"型":"なし","内容":"試験の合否は assert で表す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験の失敗は AssertionError"}
    def test_valid_request_calls_generate(self):
        result = run(self.params)
        self.assertEqual(result, {"text": "試験用の固定の文字列"})
        self.assertEqual(_FAKE.calls, [{"model_dir": "/models/img2txt", "pixels": GRID, "max_new_tokens": 8}])

    # {"責務":{"test_non_dict_params_raises_type_error":"params が dict でない時は TypeError になり、関数は呼ばれないことを確かめる。"},"引数":{"self":"unittest の試験の対象"},"戻り値":{"型":"なし","内容":"試験の合否は assert で表す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験の失敗は AssertionError"}
    def test_non_dict_params_raises_type_error(self):
        for bad in (None, [], "x", 3):
            with self.assertRaises(TypeError):
                run(bad)
        self.assertEqual(_FAKE.calls, [])

    # {"責務":{"test_model_dir_errors":"model_dir の誤り（欠落・型違い・空・空白だけ）は日本語の ValueError になることを確かめる。"},"引数":{"self":"unittest の試験の対象"},"戻り値":{"型":"なし","内容":"試験の合否は assert で表す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験の失敗は AssertionError"}
    def test_model_dir_errors(self):
        del self.params["model_dir"]
        with self.assertRaisesRegex(ValueError, "model_dir が必要です"):
            run(self.params)
        for bad in (3, None, "", "   ", "a\0b"):
            self.params["model_dir"] = bad
            with self.assertRaisesRegex(ValueError, "model_dir は空でない文字列"):
                run(self.params)
        self.assertEqual(_FAKE.calls, [])

    # {"責務":{"test_pixels_errors":"pixels の誤り（欠落・非 list・空・行の長さ違い・範囲外・整数でない・bool・縦横が 4 の倍数でない）を確かめる。"},"引数":{"self":"unittest の試験の対象"},"戻り値":{"型":"なし","内容":"試験の合否は assert で表す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験の失敗は AssertionError"}
    def test_pixels_errors(self):
        del self.params["pixels"]
        with self.assertRaisesRegex(ValueError, "pixels が必要です"):
            run(self.params)
        bad_values = [
            "abc", [], [[]], [[0, 0, 0, 0], [0, 0]], [[256, 0, 0, 0]] * 4, [[-1, 0, 0, 0]] * 4,
            [[1.5, 0, 0, 0]] * 4, [[True, 0, 0, 0]] * 4, [[[0], 0, 0, 0]] * 4,
        ]
        for bad in bad_values:
            self.params["pixels"] = bad
            with self.assertRaises(ValueError, msg=repr(bad)):
                run(self.params)
        self.params["pixels"] = [[0, 0, 0]] * 3  # 縦横が 4 の倍数でない
        with self.assertRaisesRegex(ValueError, "4 の倍数"):
            run(self.params)
        self.assertEqual(_FAKE.calls, [])

    # {"責務":{"test_max_new_tokens_errors":"max_new_tokens の誤り（欠落・bool・整数でない・1 未満）を確かめる。"},"引数":{"self":"unittest の試験の対象"},"戻り値":{"型":"なし","内容":"試験の合否は assert で表す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験の失敗は AssertionError"}
    def test_max_new_tokens_errors(self):
        del self.params["max_new_tokens"]
        with self.assertRaisesRegex(ValueError, "max_new_tokens が必要です"):
            run(self.params)
        for bad in (True, "8", 2.0, None, 0, -3):
            self.params["max_new_tokens"] = bad
            with self.assertRaises(ValueError, msg=repr(bad)):
                run(self.params)
        self.assertEqual(_FAKE.calls, [])

    # {"責務":{"test_params_not_mutated":"検査は params を変えないことを確かめる。"},"引数":{"self":"unittest の試験の対象"},"戻り値":{"型":"なし","内容":"試験の合否は assert で表す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験の失敗は AssertionError"}
    def test_params_not_mutated(self):
        before = copy.deepcopy(self.params)
        run(self.params)
        self.assertEqual(self.params, before)

    # {"責務":{"test_generate_error_passes_through":"関数が ValueError を出した時（成果物の誤り）は、そのまま ValueError として返ることを確かめる。"},"引数":{"self":"unittest の試験の対象"},"戻り値":{"型":"なし","内容":"試験の合否は assert で表す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験の失敗は AssertionError"}
    def test_generate_error_passes_through(self):
        # {"責務":{"_raise":"偽の img2txt_generate の代わりに、成果物の誤りを表す ValueError を出す"},"引数":{"req":"呼び出し側の要求（使わない）"},"戻り値":{"型":"なし","内容":"常に ValueError を出す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"常に出す"}}
        def _raise(req):
            raise ValueError("img2txt の成果物の形式・版が違います")
        original = _FAKE.img2txt_generate
        _FAKE.img2txt_generate = _raise
        try:
            with self.assertRaisesRegex(ValueError, "形式・版"):
                run(self.params)
        finally:
            _FAKE.img2txt_generate = original

    # {"責務":{"test_registry_registers_op_and_wraps_errors":"登録モジュールが操作の名前で op を並べ、検査の誤りを InputError に変えることを確かめる。"},"引数":{"self":"unittest の試験の対象"},"戻り値":{"型":"なし","内容":"試験の合否は assert で表す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験の失敗は AssertionError"}
    def test_registry_registers_op_and_wraps_errors(self):
        import assist_ops_image
        import trainer
        self.assertIn(OP_NAME, assist_ops_image.OPS)
        result = assist_ops_image.OPS[OP_NAME](self.params)
        self.assertEqual(result, {"text": "試験用の固定の文字列"})
        with self.assertRaises(trainer.InputError):
            assist_ops_image.OPS[OP_NAME]({"model_dir": "", "pixels": GRID, "max_new_tokens": 8})


if __name__ == "__main__":
    unittest.main()
