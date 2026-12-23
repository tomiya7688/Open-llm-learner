# wire_audio_duration_limit_check の run と OP_NAME を、正常系・境界値・型違い・呼び出し規格の観点で検査する unittest。
import copy
import unittest

from wire_audio_duration_limit_check import OP_NAME, run


# {"責務":"音声長さ検査の wire 層（run と OP_NAME）を unittest で検査する","処理":["上限内・超過・上限ちょうど・0秒・負の長さを検査する","上限 0・nan・無限大・bool・欠落キー・dict 以外・int 受理を検査する","OP_NAME と params 非変更、省略時の挙動を検査する"],"引数":{},"戻り値":{"型":"なし","内容":"unittest の TestCase を提供する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"各テストは失敗時に AssertionError を出す"},"補足":"neo 関数は wire 経由で呼ばれる"}
class WireAudioDurationLimitCheckTest(unittest.TestCase):

    # {"責務":"長さが上限以内なら ok が True で problems が空であることを確かめる","処理":["5 秒・上限 10 秒で run を呼ぶ","ok と problems を検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"結果が一致しない時"},"補足":"なし"}
    def test_within_limit_is_ok(self) -> None:
        result = run({"seconds": 5.0, "limit_seconds": 10.0})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # {"責務":"長さが上限を超えた時、ok が False で超過分を示す問題が出ることを確かめる","処理":["12.5 秒・上限 10 秒で run を呼ぶ","ok が False であることを検査する","超過分 2.5 が問題文に含まれることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"結果が一致しない時"},"補足":"なし"}
    def test_over_limit_reports_excess(self) -> None:
        result = run({"seconds": 12.5, "limit_seconds": 10.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("2.5", result["problems"][0])

    # {"責務":"長さが上限ちょうどなら超過とみなさず ok が True になることを確かめる","処理":["10 秒・上限 10 秒で run を呼ぶ","ok が True で problems が空であることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"結果が一致しない時"},"補足":"境界値は上限と等しい場合を許す"}
    def test_equal_to_limit_is_ok(self) -> None:
        result = run({"seconds": 10.0, "limit_seconds": 10.0})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # {"責務":"長さが 0 の時に問題として扱われることを確かめる","処理":["0 秒・上限 10 秒で run を呼ぶ","ok が False になることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"結果が一致しない時"},"補足":"なし"}
    def test_zero_seconds_is_problem(self) -> None:
        result = run({"seconds": 0.0, "limit_seconds": 10.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # {"責務":"長さが負の時に問題として扱われることを確かめる","処理":["-3 秒・上限 10 秒で run を呼ぶ","ok が False になることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"結果が一致しない時"},"補足":"なし"}
    def test_negative_seconds_is_problem(self) -> None:
        result = run({"seconds": -3.0, "limit_seconds": 10.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # {"責務":"上限が 0 の時に ValueError になることを確かめる","処理":["上限 0 で run を呼ぶ","ValueError が出ることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"},"補足":"なし"}
    def test_zero_limit_raises(self) -> None:
        with self.assertRaises(ValueError):
            run({"seconds": 5.0, "limit_seconds": 0.0})

    # {"責務":"nan の引数が ValueError で拒否されることを確かめる","処理":["seconds に nan を入れて run を呼ぶ","ValueError が出ることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"},"補足":"なし"}
    def test_nan_rejected(self) -> None:
        with self.assertRaises(ValueError):
            run({"seconds": float("nan"), "limit_seconds": 10.0})

    # {"責務":"無限大の引数が ValueError で拒否されることを確かめる","処理":["limit_seconds に無限大を入れて run を呼ぶ","ValueError が出ることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"},"補足":"なし"}
    def test_infinity_rejected(self) -> None:
        with self.assertRaises(ValueError):
            run({"seconds": 5.0, "limit_seconds": float("inf")})

    # {"責務":"bool の引数が ValueError で拒否されることを確かめる","処理":["seconds に True を入れて run を呼ぶ","ValueError が出ることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"},"補足":"bool は int の部分型だが数値として扱わない"}
    def test_bool_rejected(self) -> None:
        with self.assertRaises(ValueError):
            run({"seconds": True, "limit_seconds": 10.0})

    # {"責務":"必須キーが無い時に ValueError になることを確かめる","処理":["limit_seconds の無い params で run を呼ぶ","ValueError が出ることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"},"補足":"なし"}
    def test_missing_key_raises(self) -> None:
        with self.assertRaises(ValueError):
            run({"seconds": 5.0})

    # {"責務":"params が dict でない時に TypeError になることを確かめる","処理":["リストを params にして run を呼ぶ","TypeError が出ることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"},"補足":"なし"}
    def test_non_dict_params_raises_typeerror(self) -> None:
        with self.assertRaises(TypeError):
            run([5.0, 10.0])

    # {"責務":"int の値が float の枠で受理され、判定されることを確かめる","処理":["5 と 10 の int を渡して run を呼ぶ","ok が True であることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"結果が一致しない時"},"補足":"なし"}
    def test_int_accepted(self) -> None:
        result = run({"seconds": 5, "limit_seconds": 10})
        self.assertTrue(result["ok"])

    # {"責務":"操作の名前 OP_NAME が規定の文字列であることを確かめる","処理":["OP_NAME を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"名前が違う時"},"補足":"なし"}
    def test_op_name(self) -> None:
        self.assertEqual(OP_NAME, "utility_audio_duration_limit_check_op")

    # {"責務":"run が呼び出し側の params を変更しないことを確かめる","処理":["int の値を含む params を複製して保存する","run を呼ぶ","params が呼ぶ前と同じであることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"params が変わった時"},"補足":"int を float に変換しても params の中身は変えない"}
    def test_params_not_mutated(self) -> None:
        params = {"seconds": 5, "limit_seconds": 10}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)
        self.assertIsInstance(params["seconds"], int)

    # {"責務":"params を省略した時は空の dict として扱われ、必須キー欠落で ValueError になることを確かめる","処理":["引数なしで run を呼ぶ","ValueError が出ることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"},"補足":"なし"}
    def test_omitted_params_raises_missing_key(self) -> None:
        with self.assertRaises(ValueError):
            run()

    # {"責務":"戻り値が dict としてそのまま返ることを確かめる","処理":["正常な params で run を呼ぶ","戻り値が dict で ok と problems を持つことを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"形が違う時"},"補足":"なし"}
    def test_result_is_dict_passthrough(self) -> None:
        result = run({"seconds": 1.0, "limit_seconds": 2.0})
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), {"ok", "problems"})

    # {"責務":"文字列の引数が ValueError で拒否されることを確かめる","処理":["seconds に文字列を入れて run を呼ぶ","ValueError が出ることを検査する"],"引数":{},"戻り値":{"型":"なし","内容":"検査のみ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"},"補足":"なし"}
    def test_string_rejected(self) -> None:
        with self.assertRaises(ValueError):
            run({"seconds": "5", "limit_seconds": 10.0})


if __name__ == "__main__":
    unittest.main()
