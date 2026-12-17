# Neo の実行枠（neo_run_window_plan.run_windows の戻り値）を日本語の 1 行の文字列にする純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 枠の必須鍵は start_min・end_min・crosses_midnight・minutes の 4 つとし、欠けたら ValueError にする
# 判断: start_min・end_min は 0〜1439、minutes は 1〜1440 の int とし、範囲の外は ValueError にする。bool は int とみなさず TypeError にする
# 判断: minutes が 1440 の枠は、時刻によらず「終日」の 1 行にする
# 判断: 時刻は 2 桁の 0 埋めで「HH:MM」と書く（例: 00:05）
# 判断: 全ての枠を確かめてから文字列を作る（途中の枠が不正なら何も返さない）

from __future__ import annotations

# 一日の分（終日の長さ）
MINUTES_PER_DAY = 1440
# 枠の必須鍵
_REQUIRED_KEYS = ("start_min", "end_min", "crosses_midnight", "minutes")


# {"責務":{"_check_int_field":"枠の 1 項目の型と範囲を確かめる"},
#  "処理":["bool を除いた int か確かめ、違えば TypeError にする","minimum より小さい、または maximum より大きければ ValueError にする"],
#  "引数":{"name":"エラー文に出す項目名","value":"確かめる値","minimum":"許される最小値","maximum":"許される最大値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が範囲の外の時"},
#  "補足":["枠の start_min・end_min・minutes の確認に使う"]}
def _check_int_field(name: str, value, minimum: int, maximum: int) -> None:
    # bool は int の一種だが、分の値としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum or value > maximum:
        raise ValueError(name + " は " + str(minimum) + " 以上 " + str(maximum) + " 以下で指定してください")


# {"責務":{"_format_time":"一日の分を HH:MM の文字列にする"},
#  "処理":["時は分を 60 で割った商、分は余りにする","時と分をそれぞれ 2 桁の 0 埋めで並べる"],
#  "引数":{"minute_of_day":"一日の分（0〜1439）"},
#  "戻り値":"HH:MM の文字列（例: 09:30）",
#  "副作用":"なし",
#  "エラー":{},
#  "補足":["範囲の確認は呼び出し側（window_text）で済ませている前提"]}
def _format_time(minute_of_day: int) -> str:
    hour = minute_of_day // 60
    minute = minute_of_day % 60
    return str(hour).zfill(2) + ":" + str(minute).zfill(2)


# {"責務":{"window_text":"実行枠の一覧を、日本語の 1 行ずつの文字列の一覧にする"},
#  "処理":["plan がリストか確かめ、違えば TypeError にする","各枠が辞書で、必須鍵があり、値の型と範囲が正しいか確かめる","終日（minutes が 1440）なら「終日」にする","0 時をまたぐ枠は「（日をまたぐ）」を付ける","それ以外は「HH:MM から HH:MM まで」にする"],
#  "引数":{"plan":"neo_run_window_plan.run_windows の戻り値。各要素は {start_min・end_min・crosses_midnight・minutes} の辞書"},
#  "戻り値":"枠ごとの日本語 1 行の文字列のリスト。空なら []",
#  "副作用":"なし（引数の plan は変えない）",
#  "エラー":{"TypeError":"plan がリストでない時、要素が辞書でない時、値の型が違う時（bool を含む）","ValueError":"必須鍵が欠けた時、start_min・end_min・minutes が範囲の外の時"},
#  "補足":["空のリストを渡すと [] を返す"]}
def window_text(plan: list[dict]) -> list[str]:
    # 枠の一覧の型を確かめる
    if not isinstance(plan, list):
        raise TypeError("plan はリストで指定してください")

    # 全ての枠を先に確かめる
    for index, window in enumerate(plan):
        label = "plan[" + str(index) + "]"
        if not isinstance(window, dict):
            raise TypeError(label + " は辞書で指定してください")
        for key in _REQUIRED_KEYS:
            if key not in window:
                raise ValueError(label + " に " + key + " がありません")
        _check_int_field(label + ".start_min", window["start_min"], 0, MINUTES_PER_DAY - 1)
        _check_int_field(label + ".end_min", window["end_min"], 0, MINUTES_PER_DAY - 1)
        _check_int_field(label + ".minutes", window["minutes"], 1, MINUTES_PER_DAY)
        if not isinstance(window["crosses_midnight"], bool):
            raise TypeError(label + ".crosses_midnight は真偽値で指定してください")

    # 確かめた枠を 1 行ずつの文字列にする
    lines = []
    for window in plan:
        # 一日を通した枠は時刻によらず「終日」
        if window["minutes"] == MINUTES_PER_DAY:
            lines.append("終日")
            continue

        start_text = _format_time(window["start_min"])
        end_text = _format_time(window["end_min"])
        line = start_text + " から " + end_text + " まで"
        # 0 時をまたぐ枠には注記を付ける
        if window["crosses_midnight"]:
            line += "（日をまたぐ）"
        lines.append(line)

    return lines
