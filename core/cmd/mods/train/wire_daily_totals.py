#!/usr/bin/env python3
# 作業日報の日ごとの合計を、入力パラメータ dict から呼び出せるように接続する薄いラッパー。外部接続・ファイル入出力はない。
import daily_report

# この処理の識別名
OP_NAME = "utility_daily_totals_op"


# {"責務": "作業日報の日ごとの合計関数を、パラメータ dict から呼び出せる形で提供する", "処理": "params が dict か確かめ、rows を取り出して daily_report.daily_totals に渡し、結果を totals キーの dict で返す", "引数": "params: 入力パラメータの dict。必須キーは rows（(日付 YYYY-MM-DD, 作業時間) の組の列）", "戻り値": "{\"totals\": daily_report.daily_totals の戻り値}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でない場合は TypeError、rows キーが無い場合は ValueError、行の形式が不正な場合は daily_totals からの ValueError", "補足": "params は変更しない。daily_report.daily_totals の仕様に従う"}
def run(params: dict) -> dict:
    # 引数が dict でなければ、キーを取り出せないので拒否する
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください: %r" % (type(params).__name__,))
    # 必須キー rows が無ければ処理できないので拒否する
    if "rows" not in params:
        raise ValueError("params に必須キー rows がありません")
    rows = params["rows"]
    # 入力を変更せず、日ごとの合計を求めて結果を返す
    return {"totals": daily_report.daily_totals(rows)}
