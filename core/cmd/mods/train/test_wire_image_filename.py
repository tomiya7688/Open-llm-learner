"""wire_image_filename の配信 op の試験です。"""

import unittest

from wire_image_filename import OP_NAME, run


class WireImageFilenameTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_image_filename_op")

    def test_free_name_returned_as_is(self):
        # 既存と重ならなければ base.ext をそのまま返すか確かめる
        self.assertEqual(
            run({"existing": ["other.png"], "base": "image", "ext": ".png"}),
            {"filename": "image.png"},
        )

    def test_taken_name_gets_suffix(self):
        # 既存と重なれば base-2.ext を返すか確かめる
        self.assertEqual(
            run({"existing": ["image.png"], "base": "image", "ext": ".png"}),
            {"filename": "image-2.png"},
        )

    def test_suffix_skips_taken_numbers(self):
        # 2 も使われていれば次の空き番号を返すか確かめる
        self.assertEqual(
            run({"existing": ["image.png", "image-2.png"], "base": "image", "ext": ".png"}),
            {"filename": "image-3.png"},
        )

    def test_existing_tuple_accepted(self):
        # existing が tuple でも同じ結果になるか確かめる
        self.assertEqual(
            run({"existing": ("image.png",), "base": "image", "ext": ".png"}),
            {"filename": "image-2.png"},
        )

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run([("base", "image")])
        with self.assertRaises(TypeError):
            run("image.png")

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({"base": "image", "ext": ".png"})
        with self.assertRaises(ValueError):
            run({"existing": [], "ext": ".png"})
        with self.assertRaises(ValueError):
            run({"existing": [], "base": "image"})

    def test_invalid_ext_raises_value_error(self):
        # 拡張子の形が不正なら ValueError のまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"existing": [], "base": "image", "ext": "png"})

    def test_params_not_changed(self):
        # 入力の params と existing を変更しないか確かめる
        existing = ["image.png"]
        params = {"existing": existing, "base": "image", "ext": ".png"}
        run(params)
        self.assertEqual(existing, ["image.png"])
        self.assertEqual(params, {"existing": ["image.png"], "base": "image", "ext": ".png"})


if __name__ == "__main__":
    unittest.main()
