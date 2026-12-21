# wire_data_name_check の試験（unittest）。正常系（空でない名前）、問題の検出（空白だけ・空文字・80 文字超過）、境界（80 文字は合格、81 文字は不合格）、複数の問題の順序、省略・必須キー欠落・型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い名前で ok が True になることを確かめる","空白だけの名前で問題が一件記録されることを確かめる","空文字の名前も空白だけとして扱われることを確かめる","80 文字ちょうどは合格、81 文字は問題になることを確かめる","空白だけかつ超過の時に二件の問題が順序通りに入ることを確かめる","params の省略・必須キー欠落・型違い（name が str でない）で ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_name_check as wire


class TestWireDataNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・問題の検出・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空でない通常の名前は ok が True で problems が空になる
    def test_run_accepts_normal_name(self):
        result = wire.run({"name": "sample_dataset"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空白だけの名前は「名前が空白だけ」の問題になる
    def test_run_rejects_whitespace_only_name(self):
        result = wire.run({"name": "   "})
        self.assertEqual(result, {"ok": False, "problems": ["名前が空白だけ"]})

    # 境界: 空文字の名前も空白だけとして扱われ、問題が一件になる
    def test_run_rejects_empty_name(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": False, "problems": ["名前が空白だけ"]})

    # 境界: 80 文字ちょうどの名前は合格になる
    def test_run_accepts_name_of_exactly_max_length(self):
        result = wire.run({"name": "a" * 80})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 81 文字の名前は「80 文字を超えている」の問題になる
    def test_run_rejects_name_one_over_max_length(self):
        result = wire.run({"name": "a" * 81})
        self.assertEqual(result, {"ok": False, "problems": ["名前が 80 文字を超えている"]})

    # 範囲外: 空白だけかつ 80 文字超過の時は二件の問題が順序通りに入る
    def test_run_keeps_order_of_multiple_problems(self):
        result = wire.run({"name": " " * 81})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["名前が空白だけ", "名前が 80 文字を超えている"]},
        )

    # 正常系: 日本語を含む名前も文字数で判定され、合格になる
    def test_run_accepts_japanese_name(self):
        result = wire.run({"name": "学習データ一覧"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (123, None, b"name", ["a"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["name"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "x"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "   "}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_name_check_op")


if __name__ == "__main__":
    unittest.main()
