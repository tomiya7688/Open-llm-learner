# wire_chat_share_guard_check の試験（unittest）。正常系（個人情報なし・あり）、範囲外（負の件数）、境界（0 件）、必須キー欠落（省略を含む）、型違い（str・float・None・list、bool の件数、int の個人情報フラグ）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_share_guard_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["個人情報が無い時に ok になることを確かめる","個人情報がある時に ok が False になり problems に一件入ることを確かめる","件数 0 は許容され ok になることを確かめる","件数が負の時は neo 側の ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_share_guard_check as wire


class TestWireChatShareGuardCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 個人情報の疑いが無い時は ok になり、problems は空になる
    def test_run_returns_ok_when_no_personal_info(self):
        result = wire.run({"message_count": 3, "has_personal_info": False})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 個人情報の疑いがある時は ok が False になり、「個人情報を含むおそれ」が一件入る
    def test_run_reports_problem_when_personal_info(self):
        result = wire.run({"message_count": 3, "has_personal_info": True})
        self.assertEqual(result, {"ok": False, "problems": ["個人情報を含むおそれ"]})

    # 境界: 件数 0 は許容され、個人情報が無ければ ok になる
    def test_run_accepts_zero_count(self):
        result = wire.run({"message_count": 0, "has_personal_info": False})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数 0 で個人情報の疑いがあれば、問題が一件入る
    def test_run_zero_count_with_personal_info_reports_problem(self):
        result = wire.run({"message_count": 0, "has_personal_info": True})
        self.assertEqual(result, {"ok": False, "problems": ["個人情報を含むおそれ"]})

    # 範囲外: 件数が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"message_count": -1, "has_personal_info": False})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（message_count）が無い時は ValueError にする
    def test_run_missing_message_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"has_personal_info": False})

    # 必須キー（has_personal_info）が無い時は ValueError にする
    def test_run_missing_has_personal_info_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"message_count": 3})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 3, "has_personal_info": False})

    # 型が違う時（int でない message_count）は ValueError にする
    def test_run_wrong_type_message_count_raises_value_error(self):
        for bad in ("3", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"message_count": bad, "has_personal_info": False})

    # bool は int の部分型だが、件数としては型違いとして ValueError にする
    def test_run_bool_message_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"message_count": True, "has_personal_info": False})
        with self.assertRaises(ValueError):
            wire.run({"message_count": False, "has_personal_info": False})

    # 型が違う時（bool でない has_personal_info）は ValueError にする
    def test_run_wrong_type_has_personal_info_raises_value_error(self):
        for bad in (0, 1, "yes", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"message_count": 3, "has_personal_info": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([3, False])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda message_count, has_personal_info: True):
            result = wire.run({"message_count": 1, "has_personal_info": False})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"message_count": 3, "has_personal_info": True}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_share_guard_check_op")


if __name__ == "__main__":
    unittest.main()
