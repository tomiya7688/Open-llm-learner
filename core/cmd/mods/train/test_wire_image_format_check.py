# wire_image_format_check の試験（unittest）。許可に入る・入らない形式、集まりの種類（list・tuple・set・frozenset）、省略と params の型違い、必須キー欠落、型違い（fmt・allowed・要素）、neo 側の形式の範囲外、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_image_format_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可に入る形式は ok が True になることを確かめる","許可に入らない形式は ok が False と「画像の形式が未対応」になることを確かめる","list・tuple・set・frozenset のいずれの許可でも動くことを確かめる","params を省略した時と None・list の時の挙動を確かめる","必須キー（fmt・allowed）が無い時に ValueError になることを確かめる","型が違う時（fmt が str でない、bool、allowed が集まりでない、要素が str でない）に ValueError になることを確かめる","fmt が png・jpg・webp 以外の時に ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_image_format_check as wire


class TestWireImageFormatCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 形式が許可の集まりに入っていれば ok が True で problems が空になる
    def test_run_ok_when_format_allowed(self):
        result = wire.run({"fmt": "png", "allowed": ["png", "jpg"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 形式が許可に入っていなければ ok が False と「画像の形式が未対応」を返す
    def test_run_not_ok_when_format_not_allowed(self):
        result = wire.run({"fmt": "webp", "allowed": ["png", "jpg"]})
        self.assertEqual(result, {"ok": False, "problems": ["画像の形式が未対応"]})

    # 境界: 許可の集まりが空なら、どの形式も未対応になる
    def test_run_empty_allowed_is_not_ok(self):
        result = wire.run({"fmt": "jpg", "allowed": []})
        self.assertEqual(result, {"ok": False, "problems": ["画像の形式が未対応"]})

    # 境界: 許可は tuple・set・frozenset でも同じ判定になる
    def test_run_accepts_tuple_set_frozenset(self):
        for allowed in (("png",), {"png"}, frozenset({"png"})):
            with self.subTest(allowed=type(allowed).__name__):
                result = wire.run({"fmt": "png", "allowed": allowed})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 形式の値は png・jpg・webp の三つだけを受け付ける（それ以外は neo 側の ValueError）
    def test_run_unsupported_format_raises_value_error(self):
        for bad in ("gif", "PNG", ""):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"fmt": bad, "allowed": ["png"]})

    # 省略: params を省略すると空の dict とみなされ、fmt が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（fmt）が無い時は ValueError にする
    def test_run_missing_fmt_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"allowed": ["png"]})

    # 必須キー（allowed）が無い時は ValueError にする
    def test_run_missing_allowed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fmt": "png"})

    # 型が違う時（fmt が str でない）は ValueError にする。bool も型違いとして扱う
    def test_run_non_str_fmt_raises_value_error(self):
        for bad in (1, None, True, ["png"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"fmt": bad, "allowed": ["png"]})

    # 型が違う時（allowed が集まりでない）は ValueError にする
    def test_run_non_collection_allowed_raises_value_error(self):
        for bad in ("png", 1, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"fmt": "png", "allowed": bad})

    # 型が違う時（allowed の要素が str でない）は ValueError にする
    def test_run_non_str_allowed_item_raises_value_error(self):
        for bad in ([1], ["png", None], [b"png"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"fmt": "png", "allowed": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"fmt": "png", "allowed": ["png"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda fmt, allowed: True):
            out = wire.run({"fmt": "png", "allowed": ["png"]})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"fmt": "webp", "allowed": ["png", "jpg"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_image_format_check_op")


if __name__ == "__main__":
    unittest.main()
