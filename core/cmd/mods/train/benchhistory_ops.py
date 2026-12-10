# 評価の履歴の操作（benchmark_history_append・benchmark_history_read）と、評価のまとめ実行の履歴つき版。benchhistory と benchsuite をつなぐ入口。
# {"責務":{"module":"benchhistory と benchsuite をつなぎ、要求の検査・履歴の追記・読み戻しを行う"},
#  "処理":["要求の型と範囲を検査する","benchhistory の関数に渡す","評価の結果を履歴に残し、履歴の場所を添える"],
#  "引数":{"req":"各関数の要求（model_dir・record・limit・benchsuite の要求）"},
#  "戻り値":{"history_append_op":"path と lines","history_read_op":"records","suite_with_history":"benchmark_suite の結果（履歴がある時は history_path を含む）"},
#  "副作用":{"ファイル":"history_append_op と suite_with_history（model_dir 指定時）は履歴に追記する。history_read_op は読み取りのみ"},
#  "エラー":"入力の誤りは trainer.InputError"}
from pathlib import Path

import benchhistory
import benchsuite
import trainer

# 読み戻しの件数の既定値と範囲（要求の仕様）。
READ_DEFAULT = 10
READ_MIN = 1
READ_MAX = benchhistory.LIMIT_MAX  # 読み戻しの上限は benchhistory と同じにする（黙って切り詰めない）
# benchmark_suite の結果を履歴に残すときの名前（benchmark_suite の要求には名前が無いため固定）。
SUITE_LABEL = "benchmark_suite"


def _need_model_dir(req):
    # {"責務":{"_need_model_dir":"要求の model_dir が空でない文字列で、実在するフォルダかを検査する"},
    #  "処理":["文字列で空でないかを検査する","フォルダとして実在するかを検査する"],
    #  "引数":{"req":"要求の辞書"},"戻り値":"検査を通った model_dir の文字列",
    #  "エラー":"文字列でない・空・フォルダが無い時は trainer.InputError"}
    model_dir = req.get("model_dir")
    if not isinstance(model_dir, str) or model_dir == "":
        raise trainer.InputError("model_dir は空でない文字列で指定してください")
    if not Path(model_dir).is_dir():
        raise trainer.InputError(f"モデルのフォルダが見つかりません: {model_dir}")
    return model_dir


def _line_count(path):
    # {"責務":{"_line_count":"履歴ファイルの空でない行数を数える"},
    #  "処理":["ファイルを1行ずつ読む","空行を除いて数える"],
    #  "引数":{"path":"履歴ファイルのパス"},"戻り値":"空でない行の数",
    #  "副作用":"読み取りのみ"}
    with open(path, encoding="utf-8") as f:
        return sum(1 for line in f if line.strip() != "")


def _record_to_result(record):
    # {"責務":{"_record_to_result":"利用者の要点（平たい辞書）を append_history が読む評価の結果の形に組み替える"},
    #  "処理":["perplexity と dataset_sha256 を bench の下に置く","reproducible_rate を agreement の下に置く","pass はそのまま置く"],
    #  "引数":{"record":"要点の辞書（pass・perplexity・reproducible_rate・dataset_sha256）"},
    #  "戻り値":"append_history に渡す評価の結果の辞書",
    #  "副作用":"なし"}
    return {"pass": record.get("pass"),
            "bench": {"perplexity": record.get("perplexity"), "dataset_sha256": record.get("dataset_sha256")},
            "agreement": {"reproducible_rate": record.get("reproducible_rate")}}


def history_append_op(req):
    # {"責務":{"history_append_op":"要求を検査し、評価の要点を履歴へ1行追記して、場所と行数を返す"},
    #  "処理":["model_dir が実在するフォルダかを検査する","record が辞書で pass を持つかを検査する","要点を評価の結果の形に組み替えて append_history に渡す","履歴ファイルの行数を数えて返す"],
    #  "引数":{"req":"model_dir（必須）と record（必須。label・pass と、任意で perplexity・reproducible_rate・dataset_sha256）"},
    #  "戻り値":{"path":"履歴ファイルのパス","lines":"追記後の行数"},
    #  "副作用":"<model_dir>/bench_history.jsonl に1行追記する",
    #  "エラー":"入力の誤り・フォルダが無い時は trainer.InputError"}
    model_dir = _need_model_dir(req)
    record = req.get("record")
    if not isinstance(record, dict):
        raise trainer.InputError("record はオブジェクトで指定してください")
    if "pass" not in record:
        raise trainer.InputError("record には pass が必要です")
    benchhistory.append_history(model_dir, _record_to_result(record), record.get("label"))
    path = Path(model_dir) / benchhistory.HISTORY_NAME
    return {"path": str(path), "lines": _line_count(path)}


def history_read_op(req):
    # {"責務":{"history_read_op":"要求を検査し、履歴の末尾の件数を古い順に返す"},
    #  "処理":["model_dir が実在するフォルダかを検査する","limit が 1 から LIMIT_MAX の整数かを検査する","read_history で末尾を読む"],
    #  "引数":{"req":"model_dir（必須）と limit（任意・既定 10・1 から LIMIT_MAX の整数）"},
    #  "戻り値":{"records":"古い順の辞書のリスト"},
    #  "副作用":"読み取りのみ",
    #  "エラー":"入力の誤りは trainer.InputError"}
    model_dir = _need_model_dir(req)
    limit = req.get("limit", READ_DEFAULT)
    if isinstance(limit, bool) or not isinstance(limit, int) or not (READ_MIN <= limit <= READ_MAX):
        raise trainer.InputError(f"limit は {READ_MIN} から {READ_MAX} の整数で指定してください")
    # 読み戻しの上限は benchhistory 側（LIMIT_MAX）に合わせる。
    return {"records": benchhistory.read_history(model_dir, limit)}


def suite_with_history(req):
    # {"責務":{"suite_with_history":"benchmark_suite を実行し、model_dir があれば結果の要点を履歴へ追記する"},
    #  "処理":["benchmark_suite で評価する","model_dir（文字列）が無ければ結果をそのまま返す","あれば append_history で履歴へ追記し、history_path を添えて返す"],
    #  "引数":{"req":"benchmark_suite の要求（model_dir は任意。あれば履歴に残す）"},
    #  "戻り値":"benchmark_suite の結果。model_dir があった時だけ history_path を加えた辞書",
    #  "副作用":"model_dir 指定時は <model_dir>/bench_history.jsonl に1行追記する",
    #  "エラー":"benchmark_suite と append_history の入力の誤りは trainer.InputError"}
    result = benchsuite.benchmark_suite(req)
    model_dir = req.get("model_dir")
    if not isinstance(model_dir, str):
        return result
    benchhistory.append_history(model_dir, result, SUITE_LABEL)
    out = dict(result)
    out["history_path"] = str(Path(model_dir) / benchhistory.HISTORY_NAME)
    return out
