# {"責務": "第二十二陣（W28〜W35）の配信 op 8 件について、正常入力で dict が返り、誤り入力で InputError になることと、trainer.OPS への登録を確かめる", "処理": "各 op に正常入力と型の誤り（dict でない入力）を与えて結果を検査する。登録は serve_main と同じく setdefault で行い、名前の有無を確かめる", "引数": "なし", "戻り値": "なし（unittest の結果で示す）", "フィールド": "なし", "副作用": "trainer.OPS に assist_ops11 の 8 件を setdefault で登録する（既にあれば変えない）。学習はしない・通信もしない", "エラー": "検査が合わない時は unittest の失敗として報告する", "補足": "正常入力は各 wire_*.py の必須キーに合わせた値。誤り入力は dict でない値（wire の run が TypeError を出し、op が InputError に包む）"}

import unittest

import assist_ops11
import trainer

# 試験の対象の 8 件の op 名です。assist_ops11.OPS の鍵と一致します。
OP_NAMES = (
    "utility_eta_op",
    "utility_loss_summary_op",
    "utility_output_name_op",
    "utility_line_filter_op",
    "utility_eval_split_op",
    "utility_inference_stop_op",
    "utility_storage_plan_op",
    "utility_run_compare_op",
)

# 誤り入力として使う、dict でない値です。
BAD_INPUT = ["not", "a", "dict"]


# {"責務": "assist_ops11 の op を trainer.OPS に登録した状態にする", "処理": "serve_main と同じく setdefault で 8 件を登録する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "trainer.OPS に未登録の名前だけを足す", "エラー": "なし", "補足": "既に登録がある名前は上書きしない"}
def _register_ops():
    # assist_ops11 の全件を trainer.OPS に入れる（既存は残す）
    for name, func in assist_ops11.OPS.items():
        trainer.OPS.setdefault(name, func)


class AssistOps11AllTest(unittest.TestCase):
    # {"責務": "assist_ops11 の 8 件の試験を行う", "処理": "各 op の正常系と誤り系、登録の確認を試験メソッドとして並べる", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "試験の前に trainer.OPS へ登録する", "エラー": "なし", "補足": "各 op は正常入力 1 件と誤り入力 1 件で確かめる"}

    # 試験の前に assist_ops11 の op を trainer.OPS に登録する
    @classmethod
    def setUpClass(cls):
        _register_ops()

    # 8 件の op 名がすべて trainer.OPS の鍵にあることを確かめる
    def test_all_names_in_trainer_ops(self):
        """assist_ops11 の 8 件の op 名がすべて trainer.OPS にあることを確かめる"""
        for name in OP_NAMES:
            with self.subTest(name=name):
                self.assertIn(name, trainer.OPS)

    # eta の正常入力で dict が返ることを確かめる
    def test_eta_valid_returns_dict(self):
        """残り時間の op に正常入力を渡すと dict が返ることを確かめる"""
        out = trainer.OPS["utility_eta_op"]({"done_steps": 1, "total_steps": 4, "elapsed_s": 10.0})
        self.assertIsInstance(out, dict)

    # eta の誤り入力で InputError になることを確かめる
    def test_eta_invalid_raises_input_error(self):
        """残り時間の op に dict でない入力を渡すと InputError になることを確かめる"""
        with self.assertRaises(trainer.InputError):
            trainer.OPS["utility_eta_op"](BAD_INPUT)

    # loss_summary の正常入力で dict が返ることを確かめる
    def test_loss_summary_valid_returns_dict(self):
        """損失の要約 op に正常入力を渡すと dict が返ることを確かめる"""
        out = trainer.OPS["utility_loss_summary_op"]({"values": [1.0, 0.5, 0.25]})
        self.assertIsInstance(out, dict)

    # loss_summary の誤り入力で InputError になることを確かめる
    def test_loss_summary_invalid_raises_input_error(self):
        """損失の要約 op に dict でない入力を渡すと InputError になることを確かめる"""
        with self.assertRaises(trainer.InputError):
            trainer.OPS["utility_loss_summary_op"](BAD_INPUT)

    # output_name の正常入力で dict が返ることを確かめる
    def test_output_name_valid_returns_dict(self):
        """保存名の検査 op に正常入力を渡すと dict が返ることを確かめる"""
        out = trainer.OPS["utility_output_name_op"]({"name": "model_v1"})
        self.assertIsInstance(out, dict)

    # output_name の誤り入力で InputError になることを確かめる
    def test_output_name_invalid_raises_input_error(self):
        """保存名の検査 op に dict でない入力を渡すと InputError になることを確かめる"""
        with self.assertRaises(trainer.InputError):
            trainer.OPS["utility_output_name_op"](BAD_INPUT)

    # line_filter の正常入力で dict が返ることを確かめる
    def test_line_filter_valid_returns_dict(self):
        """行の文字数による絞り込み op に正常入力を渡すと dict が返ることを確かめる"""
        out = trainer.OPS["utility_line_filter_op"]({"lines": ["ab", "abcd"], "min_chars": 3, "max_chars": 10})
        self.assertIsInstance(out, dict)

    # line_filter の誤り入力で InputError になることを確かめる
    def test_line_filter_invalid_raises_input_error(self):
        """行の文字数による絞り込み op に dict でない入力を渡すと InputError になることを確かめる"""
        with self.assertRaises(trainer.InputError):
            trainer.OPS["utility_line_filter_op"](BAD_INPUT)

    # eval_split の正常入力で dict が返ることを確かめる
    def test_eval_split_valid_returns_dict(self):
        """固定シードの評価分割 op に正常入力を渡すと dict が返ることを確かめる"""
        out = trainer.OPS["utility_eval_split_op"]({"lines": ["a", "b", "c", "d"], "ratio": 0.5, "seed": 1})
        self.assertIsInstance(out, dict)

    # eval_split の誤り入力で InputError になることを確かめる
    def test_eval_split_invalid_raises_input_error(self):
        """固定シードの評価分割 op に dict でない入力を渡すと InputError になることを確かめる"""
        with self.assertRaises(trainer.InputError):
            trainer.OPS["utility_eval_split_op"](BAD_INPUT)

    # inference_stop の正常入力で dict が返ることを確かめる
    def test_inference_stop_valid_returns_dict(self):
        """推論の打ち切り判定 op に正常入力を渡すと dict が返ることを確かめる"""
        out = trainer.OPS["utility_inference_stop_op"](
            {"tokens_used": 10, "budget": 100, "confidence": 0.9, "threshold": 0.5}
        )
        self.assertIsInstance(out, dict)

    # inference_stop の誤り入力で InputError になることを確かめる
    def test_inference_stop_invalid_raises_input_error(self):
        """推論の打ち切り判定 op に dict でない入力を渡すと InputError になることを確かめる"""
        with self.assertRaises(trainer.InputError):
            trainer.OPS["utility_inference_stop_op"](BAD_INPUT)

    # storage_plan の正常入力で dict が返ることを確かめる
    def test_storage_plan_valid_returns_dict(self):
        """保存方式の選択 op に正常入力を渡すと dict が返ることを確かめる"""
        out = trainer.OPS["utility_storage_plan_op"](
            {"size_bytes": 1024, "recompute_s": 2.0, "load_s_per_gb": 1.0}
        )
        self.assertIsInstance(out, dict)

    # storage_plan の誤り入力で InputError になることを確かめる
    def test_storage_plan_invalid_raises_input_error(self):
        """保存方式の選択 op に dict でない入力を渡すと InputError になることを確かめる"""
        with self.assertRaises(trainer.InputError):
            trainer.OPS["utility_storage_plan_op"](BAD_INPUT)

    # run_compare の正常入力で dict が返ることを確かめる
    def test_run_compare_valid_returns_dict(self):
        """学習実行の比較 op に正常入力を渡すと dict が返ることを確かめる"""
        out = trainer.OPS["utility_run_compare_op"](
            {"a": {"loss": 0.5}, "b": {"loss": 0.4}, "metric": "loss", "lower_is_better": True}
        )
        self.assertIsInstance(out, dict)

    # run_compare の誤り入力で InputError になることを確かめる
    def test_run_compare_invalid_raises_input_error(self):
        """学習実行の比較 op に dict でない入力を渡すと InputError になることを確かめる"""
        with self.assertRaises(trainer.InputError):
            trainer.OPS["utility_run_compare_op"](BAD_INPUT)


if __name__ == "__main__":
    unittest.main()
