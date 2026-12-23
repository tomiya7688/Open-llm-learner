# wire_resume_offset_check の試験（unittest）。正常系（範囲内・境界・範囲外）、必須キー欠落、型違い（bool・文字列）、負の値、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_resume_offset_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の時に ok が True で problems が空になることを確かめる","ファイルサイズと同じ位置（境界）が ok になることを確かめる","範囲外の時に ok が False で「再開位置が範囲外」が入ることを確かめる","必須キー（offset・file_size）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・float）に ValueError になることを確かめる","負の値の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_resume_offset_check as wire


class TestWireResumeOffsetCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 再開位置がファイルサイズ未満なら ok が True で problems は空
    def test_run_within_range_is_ok(self):
        result = wire.run({"offset": 3, "file_size": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 再開位置がファイルサイズと同じなら範囲内として ok が True
    def test_run_offset_equal_to_size_is_ok(self):
        result = wire.run({"offset": 10, "file_size": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 両方とも 0 の時も範囲内として ok が True
    def test_run_zero_offset_and_zero_size_is_ok(self):
        result = wire.run({"offset": 0, "file_size": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 再開位置がファイルサイズを超えると ok が False で理由が入る
    def test_run_offset_beyond_size_is_not_ok(self):
        result = wire.run({"offset": 11, "file_size": 10})
        self.assertEqual(result, {"ok": False, "problems": ["再開位置が範囲外"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（offset）が無い時は ValueError にする
    def test_run_missing_offset_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"file_size": 10})

    # 必須キー（file_size）が無い時は ValueError にする
    def test_run_missing_file_size_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"offset": 1})

    # 型が違う時（bool・文字列・float）は ValueError にする（bool は int として扱わない）
    def test_run_wrong_type_raises_value_error(self):
        bad_values = (True, False, "3", 1.5, None)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"offset": bad, "file_size": 10})
                with self.assertRaises(ValueError):
                    wire.run({"offset": 1, "file_size": bad})

    # 値が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"offset": -1, "file_size": 10})
        with self.assertRaises(ValueError):
            wire.run({"offset": 1, "file_size": -1})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1, 10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda offset, file_size: True):
            out = wire.run({"offset": 1, "file_size": 10})
        self.assertEqual(out, {"result": True})

    # 余分なキーは neo へ渡さず無視される（引数名に無いキーは読まない）
    def test_run_ignores_extra_keys(self):
        result = wire.run({"offset": 1, "file_size": 10, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"offset": 11, "file_size": 10}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_resume_offset_check_op")


if __name__ == "__main__":
    unittest.main()
