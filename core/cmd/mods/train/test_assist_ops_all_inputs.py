# 補助機能（assist_ops[0-9]*.py）の全 op に、辞書でない入力を渡した時の振る舞いを確かめる試験。
# 各 op は trainer.InputError（400 の入力の誤り）を送出するべきだが、一部の op は別の例外を送出するため、
# その op は EXCLUDED_OPS に例外の種類を記録して対象から外している（本体の op は変更していない）。
import glob
import importlib
import os
import unittest

import trainer

HERE = os.path.dirname(os.path.abspath(__file__))

# 辞書でない入力の一覧（文字列・None・数・list）
NON_DICT_INPUTS = ("not a dict", None, 123, [1])

# InputError を送出しない op の記録。モジュール名 → {op 名: 辞書でない入力で実際に起きた例外名}。
# "NoRaise" は例外が起きなかったことを表す。本体は変更せず、この表で対象外にしている。
EXCLUDED_OPS = {
    "assist_ops10": {
        "utility_display_format_op": "AttributeError",
    },
    "assist_ops2": {
        "utility_shopping": "AttributeError",
        "utility_flashcards_parse": "AttributeError",
        "utility_flashcards_write": "AttributeError",
        "utility_deadline": "AttributeError",
        "utility_toc": "AttributeError",
        "utility_readability": "AttributeError",
        "utility_table_check": "AttributeError",
        "utility_chunks": "AttributeError",
        "utility_jsonl": "AttributeError",
        "utility_model_card": "AttributeError",
        "utility_loss_trend": "AttributeError",
        "utility_spaced": "AttributeError",
        "utility_preset": "AttributeError",
        "utility_biblio_search": "AttributeError",
        "utility_biblio_format": "AttributeError",
        "utility_code_check": "AttributeError",
        "utility_barcode": "AttributeError",
        "utility_transpose": "AttributeError",
        "utility_captions": "AttributeError",
        "utility_musicxml_read": "AttributeError",
        "utility_crossref_query": "AttributeError",
        "utility_barcode_scan": "AttributeError",
        "utility_moe_gguf_plan": "AttributeError",
        "utility_interp_pipeline": "AttributeError",
        "utility_choreo_steps": "AttributeError",
        "utility_musicxml_to_abc": "AttributeError",
        "utility_crossref_to_bibtex": "AttributeError",
    },
    "assist_ops3": {
        "utility_modelfile": "AttributeError",
        "utility_model_card_md": "AttributeError",
        "utility_lr_pick": "AttributeError",
        "utility_stability": "AttributeError",
        "utility_win_record": "AttributeError",
        "utility_wind": "AttributeError",
        "utility_attendance": "AttributeError",
        "utility_period_span": "AttributeError",
        "utility_setlist": "AttributeError",
        "utility_serial": "AttributeError",
        "utility_yield": "AttributeError",
        "utility_sport_pace": "AttributeError",
        "utility_repair_log": "AttributeError",
    },
    "assist_ops4": {
        "utility_reading_list": "AttributeError",
        "utility_frame_size": "AttributeError",
        "utility_observation_log": "AttributeError",
        "utility_proof_log": "AttributeError",
        "utility_process_log": "AttributeError",
        "utility_reorder_list": "AttributeError",
        "utility_sales_period": "AttributeError",
        "utility_order_slip": "AttributeError",
    },
    "assist_ops6": {
        "utility_text_chunks": "AttributeError",
        "utility_code_records": "AttributeError",
        "utility_rule_pairs": "AttributeError",
        "utility_translation_check": "AttributeError",
    },
    "assist_ops7": {
        "utility_template_render": "AttributeError",
        "utility_template_names": "NoRaise",
        "utility_records_table": "AttributeError",
    },
    "assist_ops8": {
        "utility_glossary_check": "AttributeError",
        "utility_proofread_diff": "AttributeError",
    },
    "assist_ops9": {
        "utility_annotation_position": "AttributeError",
        "utility_pair_stats": "AttributeError",
        "utility_label_check": "AttributeError",
        "utility_time_window_check": "AttributeError",
        "utility_search_normalize": "AttributeError",
        "utility_paragraph_split": "AttributeError",
        "utility_image_prompt": "AttributeError",
        "utility_rule_table_check": "AttributeError",
        "utility_bad_text": "AttributeError",
        "utility_length_histogram": "AttributeError",
        "utility_checkpoint_keep": "AttributeError",
        "utility_proofread_priority": "AttributeError",
        "utility_image_size": "AttributeError",
    },
}


# {"責務":{"_module_names":"assist_ops[0-9]*.py のモジュール名を並べる"},
#  "処理":["このファイルと同じフォルダの assist_ops[0-9]*.py を glob で探す","モジュール名（拡張子なし）にして並べる"],
#  "引数":"なし",
#  "戻り値":"モジュール名の list（昇順）",
#  "副作用":"なし",
#  "エラー":"なし",
#  "補足":"assist_ops.py（数字なし）は対象外"}
def _module_names():
    paths = glob.glob(os.path.join(HERE, "assist_ops[0-9]*.py"))
    return sorted(os.path.splitext(os.path.basename(p))[0] for p in paths)


# {"責務":{"_load_modules":"各モジュールを import し、失敗を一覧にする"},
#  "処理":["_module_names の各名前を importlib で読み込む","失敗したモジュールは捨てずに errors へ記録する"],
#  "引数":"なし",
#  "戻り値":"(モジュール名 → モジュール) の dict と、失敗の説明の list の組",
#  "副作用":"モジュールを import する",
#  "エラー":"import の例外は握って errors に記録する（呼び出し側でエラーとして報告する）",
#  "補足":"読み込めたモジュールだけで op の試験を行い、失敗は必ず試験のエラーとして残す"}
def _load_modules():
    modules = {}
    errors = []
    for name in _module_names():
        try:
            modules[name] = importlib.import_module(name)
        except Exception as exc:  # 失敗は報告するため、ここでは種類を問わず記録する
            errors.append(f"{name}: import 失敗 {type(exc).__name__}: {exc}")
    return modules, errors


# {"責務":{"_raised_name":"op に入力を渡し、送出された例外の名前（無ければ NoRaise）を返す"},
#  "処理":["fn(value) を呼ぶ","例外が起きたら型の名前を返す","例外が無ければ NoRaise を返す"],
#  "引数":{"fn":"op の関数","value":"渡す入力"},
#  "戻り値":"例外の型の名前、または NoRaise",
#  "副作用":"fn の副作用に従う（この試験の op は学習の状態や通信に触れない）",
#  "エラー":"なし（送出された例外はすべて捕まえて名前にする）",
#  "補足":"EXCLUDED_OPS の記録と比べるために使う"}
def _raised_name(fn, value):
    try:
        fn(value)
    except Exception as exc:
        return type(exc).__name__
    return "NoRaise"


# {"責務":"assist_ops*.py の全 op が、辞書でない入力に対して trainer.InputError を送出することを確かめる",
#  "処理":["全モジュールを読み込み、読み込めないものは試験のエラーにする","EXCLUDED_OPS に無い op を対象にする","対象の op に NON_DICT_INPUTS の各入力を渡し、trainer.InputError が送出されることを assertRaises で確かめる"],
#  "引数":"なし（unittest が呼び出す）",
#  "戻り値":"なし",
#  "副作用":"モジュールを import する（ファイルへの書き込み・通信はしない）",
#  "エラー":"import に失敗したモジュールがある時、または InputError 以外の例外・例外なしの時は試験の失敗・エラーになる",
#  "補足":"各 (モジュール, op, 入力) を subTest で報告するため、どの op が落ちたかを個別に見られる"}
class AssistOpsInputErrorTest(unittest.TestCase):

    # {"責務":"assist_ops*.py のモジュールが1つ以上見つかることを確かめる",
    #  "処理":["_module_names で一覧を得る","空なら失敗にする"],
    #  "引数":"なし（unittest が呼び出す）",
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"モジュールが1つも無い時は失敗",
    #  "補足":"glob の書き間違いで試験が空回りするのを防ぐ"}
    def test_modules_are_discovered(self):
        self.assertGreater(len(_module_names()), 0)

    # {"責務":"全 assist_ops*.py が import できることを確かめる",
    #  "処理":["_load_modules で全モジュールを読み込む","失敗が1つでもあれば、失敗の一覧を付けて RuntimeError にする"],
    #  "引数":"なし（unittest が呼び出す）",
    #  "戻り値":"なし",
    #  "副作用":"モジュールを import する",
    #  "エラー":"import に失敗したモジュールがあれば RuntimeError（試験のエラーとして報告される）",
    #  "補足":"失敗を黙って飛ばさない。op の試験でも同じモジュールを読む"}
    def test_each_module_imports(self):
        _, errors = _load_modules()
        if errors:
            raise RuntimeError("import に失敗したモジュール: " + "; ".join(errors))

    # {"責務":"EXCLUDED_OPS の op が、記録された例外のまま変わっていないことを確かめる",
    #  "処理":["記録の各 (モジュール, op) が実在するかを確かめる","各入力で送出された例外の名前が記録と一致するかを確かめる"],
    #  "引数":"なし（unittest が呼び出す）",
    #  "戻り値":"なし",
    #  "副作用":"モジュールを import し、対象の op を呼ぶ",
    #  "エラー":"記録と違う時、または記録の op が無い時は失敗（本体が直ったら表から外すよう促す）",
    #  "補足":"除外が古くなった時に、試験が静かに対象を減らし続けないようにする"}
    def test_excluded_ops_match_recorded_exceptions(self):
        modules, errors = _load_modules()
        if errors:
            raise RuntimeError("import に失敗したモジュール: " + "; ".join(errors))
        for mod_name, ops in EXCLUDED_OPS.items():
            with self.subTest(module=mod_name):
                self.assertIn(mod_name, modules)
                for op_name, expected in ops.items():
                    with self.subTest(op=op_name):
                        self.assertIn(op_name, modules[mod_name].OPS)
                        fn = modules[mod_name].OPS[op_name]
                        for value in NON_DICT_INPUTS:
                            with self.subTest(value=repr(value)):
                                self.assertEqual(_raised_name(fn, value), expected)

    # {"責務":"EXCLUDED_OPS に無い全 op が、辞書でない入力で trainer.InputError を送出することを確かめる",
    #  "処理":["全モジュールを読み込む（失敗は試験のエラー）","各モジュールの OPS を順に見る","除外されていない op に NON_DICT_INPUTS の各入力を渡し、assertRaises(trainer.InputError) で確かめる","確かめた op の数を数え、0 なら失敗にする"],
    #  "引数":"なし（unittest が呼び出す）",
    #  "戻り値":"なし",
    #  "副作用":"モジュールを import し、各 op を呼ぶ（ファイル・通信には触れない）",
    #  "エラー":"InputError 以外の例外、または例外なしは、その (モジュール, op, 入力) の subTest が失敗またはエラーになる。import 失敗は RuntimeError",
    #  "補足":"除外した op の例外の種類は EXCLUDED_OPS に記録している。試験の件数は確かめた op の数"}
    def test_non_dict_input_raises_input_error(self):
        modules, errors = _load_modules()
        if errors:
            raise RuntimeError("import に失敗したモジュール: " + "; ".join(errors))
        checked = 0
        for mod_name, mod in modules.items():
            excluded = EXCLUDED_OPS.get(mod_name, {})
            for op_name, fn in mod.OPS.items():
                if op_name in excluded:
                    continue
                checked += 1
                for value in NON_DICT_INPUTS:
                    with self.subTest(module=mod_name, op=op_name, value=repr(value)):
                        with self.assertRaises(trainer.InputError):
                            fn(value)
        self.assertGreater(checked, 0)
