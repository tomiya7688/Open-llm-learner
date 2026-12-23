"""W95〜W102 の操作（assist_ops18〜assist_ops22）が import する 12 本の配線の、異常入力に対する振る舞いを確かめる試験。

対象の配線は assist_ops18〜22 の先頭の import 文から求めた（wire_bench_record・wire_adaptive_halt・wire_bitnet_quant・
wire_hf_token_source・wire_hf_token_display・wire_hf_cli_args・wire_hf_fetch_plan・wire_hf_live_check・
wire_unchecked_items・wire_unread_members・wire_token_window_split・wire_trim_context）。
各配線について、欠落・型違い・空文字・dict でない params の 4 系統を確かめる。配線は変更しない。
"""

import unittest

import wire_adaptive_halt
import wire_bench_record
import wire_bitnet_quant
import wire_hf_cli_args
import wire_hf_fetch_plan
import wire_hf_live_check
import wire_hf_token_display
import wire_hf_token_source
import wire_token_window_split
import wire_trim_context
import wire_unchecked_items
import wire_unread_members


# {"責務":"空文字や空の値を与えた時に、結果が dict か ValueError のどちらかであり、TypeError などの想定外の例外にならないことを確かめる",
#  "処理":["fn(params) を呼ぶ","dict が返れば合格とする","ValueError が出れば合格とする","それ以外の例外はそのまま送出して失敗にする"],
#  "引数":{"testcase":"unittest.TestCase。検査の結果を書き込む対象","fn":"配線の run 関数","params":"空の値を含む params"},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"結果が dict でも ValueError でもない場合は、テストが失敗する",
#  "補足":"配線側に空文字の仕様が文書化されていない場合の共通の判定に使う"}
def _assert_dict_or_value_error(testcase, fn, params):
    # 正常に dict を返すか、ValueError で拒否すれば合格
    try:
        result = fn(params)
    except ValueError:
        return
    # 例外が出なかった場合は、結果が dict であることを確かめる
    testcase.assertIsInstance(result, dict)


# {"責務":"bench_record 配線（utility_bench_record_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空文字・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"配線の振る舞いが想定と違えば試験が失敗する",
#  "補足":"必要キーは REQUIRED_KEYS の 9 個（name・arch・bpb・task_acc・ram_gb・vram_gb・tokens_per_sec・watt・seed）。空文字は仕様の記載が無いため dict か ValueError を確かめる"}
class BenchRecordWireErrorTest(unittest.TestCase):
    # 有効な params の基準値（欠落・型違いの試験は、これから 1 つ崩して使う）
    BASE = {
        "name": "n",
        "arch": "a",
        "bpb": 1,
        "task_acc": 1,
        "ram_gb": 1,
        "vram_gb": 1,
        "tokens_per_sec": 1,
        "watt": 1,
        "seed": 1,
    }

    # {"責務":"必須キー seed が欠けた時に ValueError になることを確かめる",
    #  "処理":["基準値から seed を取り除く","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし（基準値の辞書は複製して使う）",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"欠落キーは配線側の検査で拒否される"}
    def test_missing_required_key_raises_value_error(self):
        params = dict(self.BASE)
        del params["seed"]
        with self.assertRaises(ValueError):
            wire_bench_record.run(params)

    # {"責務":"name に list を渡した時に ValueError になることを確かめる",
    #  "処理":["name を要素 1 つの list にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"型の検査は make_record が ValueError で行う"}
    def test_wrong_type_list_for_name_raises_value_error(self):
        params = dict(self.BASE, name=["x"])
        with self.assertRaises(ValueError):
            wire_bench_record.run(params)

    # {"責務":"name に空文字を渡した時、dict か ValueError のどちらかになることを確かめる",
    #  "処理":["name を空文字にする","dict か ValueError かを確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError などが出れば失敗",
    #  "補足":"配線の docstring に空文字の仕様は無いため、共通の判定を使う"}
    def test_empty_string_name_returns_dict_or_value_error(self):
        _assert_dict_or_value_error(self, wire_bench_record.run, dict(self.BASE, name=""))

    # {"責務":"dict でない params（list）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に list を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_bench_record.run([])


# {"責務":"adaptive_halt 配線（utility_adaptive_halt_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空の値・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"配線の振る舞いが想定と違えば試験が失敗する",
#  "補足":"必須キーは deltas・threshold・min_steps。この配線には文字列の必須キーが無いため、空文字の代わりに空の deltas を使う"}
class AdaptiveHaltWireErrorTest(unittest.TestCase):
    # {"責務":"必須キー min_steps が欠けた時に ValueError になることを確かめる",
    #  "処理":["min_steps を除いた params を作る","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"欠落キーは配線側の検査で拒否される"}
    def test_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_adaptive_halt.run({"deltas": [0.5], "threshold": 0.2})

    # {"責務":"deltas に文字列を渡した時に ValueError になることを確かめる",
    #  "処理":["deltas を文字列 abc にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"要素の型の検査は should_halt が ValueError で行う"}
    def test_wrong_type_str_for_deltas_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_adaptive_halt.run({"deltas": "abc", "threshold": 0.2, "min_steps": 1})

    # {"責務":"deltas に空の list を渡した時、dict か ValueError のどちらかになることを確かめる",
    #  "処理":["deltas を空 list にする","dict か ValueError かを確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError などが出れば失敗",
    #  "補足":"文字列の必須キーが無いため、空文字の代わりに空の値で確かめる"}
    def test_empty_deltas_returns_dict_or_value_error(self):
        _assert_dict_or_value_error(
            self, wire_adaptive_halt.run, {"deltas": [], "threshold": 0.2, "min_steps": 1}
        )

    # {"責務":"dict でない params（str）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に文字列を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_adaptive_halt.run("abc")


# {"責務":"bitnet_quant 配線（utility_bitnet_quant_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空の値・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"配線の振る舞いが想定と違えば試験が失敗する",
#  "補足":"必須キーは weights のみ。文字列の必須キーが無いため、空文字の代わりに空の weights を使う"}
class BitnetQuantWireErrorTest(unittest.TestCase):
    # {"責務":"weights キーが無い時に ValueError になることを確かめる",
    #  "処理":["空の dict を渡す","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"配線側で weights の有無を検査する"}
    def test_missing_weights_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_bitnet_quant.run({})

    # {"責務":"weights に文字列を渡した時に ValueError になることを確かめる",
    #  "処理":["weights を文字列 abc にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"要素の数値検査は quantize_ternary が ValueError で行う"}
    def test_wrong_type_str_for_weights_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_bitnet_quant.run({"weights": "abc"})

    # {"責務":"weights に空の list を渡した時、dict か ValueError のどちらかになることを確かめる",
    #  "処理":["weights を空 list にする","dict か ValueError かを確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError などが出れば失敗",
    #  "補足":"文字列の必須キーが無いため、空文字の代わりに空の値で確かめる"}
    def test_empty_weights_returns_dict_or_value_error(self):
        _assert_dict_or_value_error(self, wire_bitnet_quant.run, {"weights": []})

    # {"責務":"dict でない params（list）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に list を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_bitnet_quant.run([1.0, 2.0])


# {"責務":"hf_token_source 配線（utility_hf_token_source_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空文字・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"配線の振る舞いが想定と違えば試験が失敗する",
#  "補足":"redact モードの必須キーは text と token。空のトークンは hf_token_source が ValueError で拒否する"}
class HfTokenSourceWireErrorTest(unittest.TestCase):
    # {"責務":"redact モードで必須キー token が欠けた時に ValueError になることを確かめる",
    #  "処理":["mode を redact にし、token を入れずに run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"欠落キーは配線側の検査で拒否される"}
    def test_missing_token_key_in_redact_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_hf_token_source.run({"mode": "redact", "text": "x"})

    # {"責務":"redact モードで text に list を渡した時に ValueError になることを確かめる",
    #  "処理":["text を要素 1 つの list にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"型の検査は hf_token_source.redact が ValueError で行う"}
    def test_wrong_type_list_for_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_hf_token_source.run({"mode": "redact", "text": ["x"], "token": "abc"})

    # {"責務":"redact モードで token に空文字を渡した時に ValueError になることを確かめる",
    #  "処理":["token を空文字にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"空のトークンは伏せ字化できないため、hf_token_source が ValueError で拒否する"}
    def test_empty_string_token_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_hf_token_source.run({"mode": "redact", "text": "abc", "token": ""})

    # {"責務":"dict でない params（str）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に文字列を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_hf_token_source.run("redact")


# {"責務":"hf_token_display 配線（utility_hf_token_display_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空文字・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"配線の振る舞いが想定と違えば試験が失敗する",
#  "補足":"配線の docstring は token の型違いを TypeError と定めている。依頼文の ValueError の期待とは異なるため、文書の記載どおり TypeError を確かめる"}
class HfTokenDisplayWireErrorTest(unittest.TestCase):
    # {"責務":"token キーが無い時に ValueError になることを確かめる",
    #  "処理":["空の dict を渡す","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"配線は値を推測せず拒否する"}
    def test_missing_token_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_hf_token_display.run({})

    # {"責務":"token に list を渡した時に配線の文書どおり TypeError になることを確かめる",
    #  "処理":["token を要素 1 つの list にする","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線の docstring に「token の型違いは neo_hf_token_display 経由で TypeError」と明記されているため、その契約に合わせる"}
    def test_wrong_type_list_for_token_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_hf_token_display.run({"token": ["x"]})

    # {"責務":"token に空文字を渡した時、dict か ValueError のどちらかになることを確かめる",
    #  "処理":["token を空文字にする","dict か ValueError かを確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError などが出れば失敗",
    #  "補足":"文書に空文字の仕様は無いため共通の判定を使う"}
    def test_empty_string_token_returns_dict_or_value_error(self):
        _assert_dict_or_value_error(self, wire_hf_token_display.run, {"token": ""})

    # {"責務":"dict でない params（list）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に list を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_hf_token_display.run(["hf_token"])


# {"責務":"hf_cli_args 配線（utility_hf_cli_args_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空の値・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"配線の振る舞いが想定と違えば試験が失敗する",
#  "補足":"必須キーは argv（list）と environ（dict）。argv の型違いは配線が ValueError で拒否する。空の argv は parse_args が --repo 必須として拒否する"}
class HfCliArgsWireErrorTest(unittest.TestCase):
    # {"責務":"必須キー environ が欠けた時に ValueError になることを確かめる",
    #  "処理":["argv だけを入れた dict を作る","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"欠落キーは配線側の検査で拒否される"}
    def test_missing_environ_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_hf_cli_args.run({"argv": []})

    # {"責務":"argv に文字列を渡した時に ValueError になることを確かめる",
    #  "処理":["argv を文字列 x にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"配線は list 以外の argv を型違いとして拒否する"}
    def test_wrong_type_str_for_argv_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_hf_cli_args.run({"argv": "x", "environ": {}})

    # {"責務":"argv が空の list の時、dict か ValueError のどちらかになることを確かめる",
    #  "処理":["argv を空 list にする","dict か ValueError かを確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError などが出れば失敗",
    #  "補足":"文字列の必須キーが無いため、空文字の代わりに空の argv で確かめる。parse_args は --repo 必須で ValueError を出す"}
    def test_empty_argv_returns_dict_or_value_error(self):
        _assert_dict_or_value_error(self, wire_hf_cli_args.run, {"argv": [], "environ": {}})

    # {"責務":"dict でない params（list）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に list を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_hf_cli_args.run([])


# {"責務":"hf_fetch_plan 配線（utility_hf_fetch_plan_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空文字・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"配線の振る舞いが想定と違えば試験が失敗する",
#  "補足":"必須キーは repo・filename・dest_dir。配線の docstring は、型違いを TypeError、空文字を ValueError と定めている。依頼文の期待と異なる型違いは、文書の記載どおり TypeError を確かめる"}
class HfFetchPlanWireErrorTest(unittest.TestCase):
    # {"責務":"必須キー dest_dir が欠けた時に ValueError になることを確かめる",
    #  "処理":["dest_dir を除いた params を作る","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"欠落キーは配線側の検査で拒否される"}
    def test_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_hf_fetch_plan.run({"repo": "a/b", "filename": "f.bin"})

    # {"責務":"repo に list を渡した時に配線の文書どおり TypeError になることを確かめる",
    #  "処理":["repo を要素 1 つの list にする","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線の docstring に「値が str でなければ TypeError」と明記されているため、その契約に合わせる"}
    def test_wrong_type_list_for_repo_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_hf_fetch_plan.run({"repo": ["a/b"], "filename": "f.bin", "dest_dir": "d"})

    # {"責務":"filename に空文字を渡した時に ValueError になることを確かめる",
    #  "処理":["filename を空文字にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"配線の docstring に「空文字なら ValueError」と明記されている"}
    def test_empty_string_filename_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_hf_fetch_plan.run({"repo": "a/b", "filename": "", "dest_dir": "d"})

    # {"責務":"dict でない params（str）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に文字列を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_hf_fetch_plan.run("a/b")


# {"責務":"hf_live_check 配線（utility_hf_live_check_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空文字・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"配線の振る舞いが想定と違えば試験が失敗する",
#  "補足":"必須キーは repo（空でない str）。repo が無い・空・str 以外は配線の検査で ValueError になる"}
class HfLiveCheckWireErrorTest(unittest.TestCase):
    # {"責務":"repo が無い空の dict の時に ValueError になることを確かめる",
    #  "処理":["空の dict を渡す","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"repo が無い時は配線の検査で拒否される"}
    def test_missing_repo_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_hf_live_check.run({})

    # {"責務":"repo に list を渡した時に ValueError になることを確かめる",
    #  "処理":["repo を要素 1 つの list にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"配線は str 以外の repo を ValueError で拒否する"}
    def test_wrong_type_list_for_repo_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_hf_live_check.run({"repo": ["a/b"]})

    # {"責務":"repo に空文字を渡した時に ValueError になることを確かめる",
    #  "処理":["repo を空文字にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"配線の docstring に「空文字は ValueError」と明記されている"}
    def test_empty_string_repo_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_hf_live_check.run({"repo": ""})

    # {"責務":"dict でない params（list）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に list を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_hf_live_check.run(["a/b"])


# {"責務":"unchecked_items 配線（utility_unchecked_items_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空の値・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"配線の振る舞いが想定と違えば試験が失敗する",
#  "補足":"必須キーは items と checked（どちらも list）。この配線には文字列の必須キーが無いため、空文字の代わりに空の items を使う"}
class UncheckedItemsWireErrorTest(unittest.TestCase):
    # {"責務":"必須キー checked が欠けた時に ValueError になることを確かめる",
    #  "処理":["items だけを入れた dict を作る","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"欠落キーは配線側の検査で拒否される"}
    def test_missing_checked_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_unchecked_items.run({"items": []})

    # {"責務":"items に文字列を渡した時に ValueError になることを確かめる",
    #  "処理":["items を文字列 ab にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"一覧でない items は unchecked_items が ValueError で拒否する"}
    def test_wrong_type_str_for_items_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_unchecked_items.run({"items": "ab", "checked": []})

    # {"責務":"items に空の list を渡した時、dict か ValueError のどちらかになることを確かめる",
    #  "処理":["items を空 list にする","dict か ValueError かを確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError などが出れば失敗",
    #  "補足":"文字列の必須キーが無いため、空文字の代わりに空の値で確かめる"}
    def test_empty_items_returns_dict_or_value_error(self):
        _assert_dict_or_value_error(self, wire_unchecked_items.run, {"items": [], "checked": []})

    # {"責務":"dict でない params（list）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に list を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_unchecked_items.run([])


# {"責務":"unread_members 配線（utility_unread_members_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空の値・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"配線の振る舞いが想定と違えば試験が失敗する",
#  "補足":"必須キーは roster と read（どちらも list）。文字列の必須キーが無いため、空文字の代わりに空の値を使う"}
class UnreadMembersWireErrorTest(unittest.TestCase):
    # {"責務":"必須キー read が欠けた時に ValueError になることを確かめる",
    #  "処理":["roster だけを入れた dict を作る","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"欠落キーは配線側の検査で拒否される"}
    def test_missing_read_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_unread_members.run({"roster": []})

    # {"責務":"roster に文字列を渡した時に ValueError になることを確かめる",
    #  "処理":["roster を空文字にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"名簿が一覧でなければ unread_members が ValueError で拒否する。空文字でも型違いとして拒否される"}
    def test_wrong_type_str_for_roster_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_unread_members.run({"roster": "", "read": []})

    # {"責務":"roster と read が空の list の時、dict か ValueError のどちらかになることを確かめる",
    #  "処理":["roster と read を空 list にする","dict か ValueError かを確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError などが出れば失敗",
    #  "補足":"文字列の必須キーが無いため、空文字の代わりに空の値で確かめる"}
    def test_empty_lists_return_dict_or_value_error(self):
        _assert_dict_or_value_error(self, wire_unread_members.run, {"roster": [], "read": []})

    # {"責務":"dict でない params（str）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に文字列を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_unread_members.run("roster")


# {"責務":"token_window_split 配線（utility_token_window_split_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空の値・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"型違いの試験は配線の契約（ValueError）と実際の振る舞い（TypeError）が食い違うため expectedFailure にする",
#  "補足":"必須キーは token_ids・window・stride。配線の docstring は型違いの例外を定めず、split_token_windows の例外をそのまま伝えると書いている"}
class TokenWindowSplitWireErrorTest(unittest.TestCase):
    # {"責務":"必須キー stride が欠けた時に ValueError になることを確かめる",
    #  "処理":["stride を除いた params を作る","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"欠落キーは配線側の検査で拒否される"}
    def test_missing_stride_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_token_window_split.run({"token_ids": [1, 2, 3], "window": 2})

    # {"責務":"token_ids に文字列を渡した時に ValueError になることを期待する（現状は TypeError になるため expectedFailure）",
    #  "処理":["token_ids を文字列 abc にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"実際には split_token_windows が TypeError を出すため、この試験は失敗する（expectedFailure として記録）",
    #  "補足":"依頼文の期待（型違いは ValueError）に対する未達。配線は修正せず記録のみ行う"}
    @unittest.expectedFailure
    def test_wrong_type_str_for_token_ids_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_token_window_split.run({"token_ids": "abc", "window": 2, "stride": 1})

    # {"責務":"token_ids が空の list の時、dict か ValueError のどちらかになることを確かめる",
    #  "処理":["token_ids を空 list にする","dict か ValueError かを確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError などが出れば失敗",
    #  "補足":"文字列の必須キーが無いため、空文字の代わりに空の値で確かめる"}
    def test_empty_token_ids_returns_dict_or_value_error(self):
        _assert_dict_or_value_error(
            self, wire_token_window_split.run, {"token_ids": [], "window": 2, "stride": 1}
        )

    # {"責務":"dict でない params（list）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に list を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_token_window_split.run([1, 2, 3])


# {"責務":"trim_context 配線（utility_trim_context_op）の異常入力を確かめる",
#  "処理":"欠落・型違い・空の値・dict でない params の 4 系統の試験を行う",
#  "引数":"なし（unittest が起動する）",
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"配線の振る舞いが想定と違えば試験が失敗する",
#  "補足":"必須キーは messages（list）と budget_tokens。文字列の必須キーが無いため、空文字の代わりに空の messages を使う"}
class TrimContextWireErrorTest(unittest.TestCase):
    # {"責務":"必須キー budget_tokens が欠けた時に ValueError になることを確かめる",
    #  "処理":["messages だけを入れた dict を作る","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"欠落キーは配線側の検査で拒否される"}
    def test_missing_budget_tokens_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_trim_context.run({"messages": []})

    # {"責務":"messages に文字列を渡した時に ValueError になることを確かめる",
    #  "処理":["messages を文字列 x にする","run を呼ぶ","ValueError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"ValueError が出なければ失敗",
    #  "補足":"発言の列が list でなければ trim_context が ValueError で拒否する"}
    def test_wrong_type_str_for_messages_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_trim_context.run({"messages": "x", "budget_tokens": 100})

    # {"責務":"messages が空の list の時、dict か ValueError のどちらかになることを確かめる",
    #  "処理":["messages を空 list にする","dict か ValueError かを確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError などが出れば失敗",
    #  "補足":"文字列の必須キーが無いため、空文字の代わりに空の値で確かめる"}
    def test_empty_messages_returns_dict_or_value_error(self):
        _assert_dict_or_value_error(self, wire_trim_context.run, {"messages": [], "budget_tokens": 100})

    # {"責務":"dict でない params（str）を渡した時に TypeError になることを確かめる",
    #  "処理":["params に文字列を渡す","run を呼ぶ","TypeError を期待する"],
    #  "引数":"なし",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"TypeError が出なければ失敗",
    #  "補足":"配線は dict 以外を最初に拒否する"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_trim_context.run("messages")


if __name__ == "__main__":
    unittest.main()
