#!/usr/bin/env python3
# txt2img の要求の試験: 指示の検査、大きさと seed の検査、Task と Runtime の矛盾の拒否。
# {"責務":{"Txt2ImgTest":"LLM の指示を画像生成 Runtime への要求にする時の検査を確かめる"},
#  "処理":["正しい要求が組み立つことを確かめる","指示・大きさ・seed の範囲外を拒否する","画像の出力を文章の Runtime に割り当てると拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judgment  # noqa: E402
import txt2img  # noqa: E402


class Txt2ImgTest(unittest.TestCase):
    # {"責務":{"Txt2ImgTest":"txt2img の要求の検査"},
    #  "処理":["組み立ての成功と拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_valid_request_is_built(self):
        # 正しい指示は、image-gen 向けの要求になる
        res = txt2img.build_request({"prompt": "a red bicycle", "width": 256, "height": 128, "seed": 3})
        self.assertEqual(res["runtime"], "image-gen")
        self.assertEqual(res["request"], {"prompt": "a red bicycle", "width": 256, "height": 128, "seed": 3})

    def test_empty_or_long_prompt_is_rejected(self):
        # 空の指示と長すぎる指示は拒否
        with self.assertRaises(ValueError):
            txt2img.build_request({"prompt": "   "})
        with self.assertRaises(ValueError):
            txt2img.build_request({"prompt": "x" * (txt2img.MAX_PROMPT + 1)})

    def test_bad_size_and_seed_are_rejected(self):
        # 8 の倍数でない大きさ・範囲外・真偽値の大きさ・負の seed は拒否
        for bad in ({"width": 100}, {"height": 32}, {"width": 2048}, {"width": True}):
            with self.assertRaises(ValueError):
                txt2img.build_request({"prompt": "p", **bad})
        with self.assertRaises(ValueError):
            txt2img.build_request({"prompt": "p", "seed": -1})

    def test_image_output_on_text_runtime_is_rejected(self):
        # 画像を返せない Runtime に画像の出力を割り当てると矛盾
        with self.assertRaises(ValueError):
            judgment.check_task({"input": "text", "output": "image"}, "native")


if __name__ == "__main__":
    unittest.main()
