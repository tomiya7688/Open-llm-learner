# wire_chat_history_trim_check の試験（unittest）。正常系、範囲外（上限ちょうど・超過・負の件数・上限 0）、必須キー欠落、型違い（bool・str 等）、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_history_trim_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下・上限ちょうどで ok になることを確かめる","上限を超えると ok が False になり problems に一件入ることを確かめる","範囲外（負の件数・上限 0）で ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_history_trim_check as wire


class TestWireChatHistoryTrimCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数が上限より少ないと ok になり、problems は空になる
    def test_run_returns_ok_when_under_limit(self):
        result = wire.run({"history_count": 3, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 件数が上限ちょうどなら ok になる（境界値）
    def test_run_returns_ok_when_equal_to_limit(self):
        result = wire.run({"history_count": 5, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が上限を超えると ok が False になり、problems に「履歴を切り詰める必要あり」が一件入る
    def test_run_reports_problem_when_over_limit(self):
        result = wire.run({"history_count": 6, "limit": 5})
        self.assertEqual(result, {"ok": False, "problems": ["履歴を切り詰める必要あり"]})

    # 範囲外: 件数 0 は上限 1 以上の時 ok になる（下限の境界）
    def test_run_returns_ok_for_zero_count(self):
        result = wire.run({"history_count": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が負の時は関数が ValueError を送出し、そのまま伝える
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"history_count": -1, "limit": 5})

    # 範囲外: 上限が 0 の時は関数が ValueError を送出し、そのまま伝える
    def test_run_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"history_count": 1, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（history_count）が無い時は ValueError にする
    def test_run_missing_history_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 5})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"history_count": 3})

    # 必須キーの名前が違う時も、該当するキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 3, "limit": 5})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, "3", 2.5, ["3"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"history_count": bad, "limit": 5})
                with self.assertRaises(ValueError):
                    wire.run({"history_count": 3, "limit": bad})

    # bool は int として扱わず、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"history_count": True, "limit": 5})
        with self.assertRaises(ValueError):
            wire.run({"history_count": 3, "limit": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([3, 5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"history_count": 6, "limit": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_history_trim_check_op")


if __name__ == "__main__":
    unittest.main()
