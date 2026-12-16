# 収穫の作物別合計（U4216）。作物と量と日付の記録を作物ごとに集計し、合計と回数を返す。
# 外部接続や保存は行わず、引数の行だけで計算する。量は 0 以上の有限の数に限る。
# 作物名は前後の空白を取り除かず、そのまま比較する（推測で表記を揃えない）。
# {"責務":{"module":"収穫の記録を作物ごとに合計し、回数を数える"},
#  "処理":["_check_amount: 量を 0 以上の有限の数として検査する","_check_date: 日付を YYYY-MM-DD の実在する日として検査する","_check_row: 1行の作物・量・日付を検査する","harvest_by_crop: 全行を検査し、作物ごとに合計と回数を出す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import datetime
import math


# {"責務":{"_check_amount":"量が 0 以上の有限の数かを検査する"},
#  "処理":["bool を拒否する","int・float 以外を拒否する","inf・nan を拒否する","負の値を拒否する","float にして返す"],
#  "引数":{"value":"検査する量","name":"エラー文に出す項目名"},
#  "戻り値":"検査済みの量（float）",
#  "エラー":{"ValueError":"数でない・bool・有限でない・負の場合"}}
def _check_amount(value, name):
    # bool は int の一種だが、収穫の量としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    # inf・nan は合計に使えないので拒否する
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    # 収穫の量は負にならないので拒否する
    if value < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return float(value)


# {"責務":{"_check_date":"日付が YYYY-MM-DD 形式の実在する日かを検査する"},
#  "処理":["文字列かを確かめる","datetime.date.fromisoformat で解析する","解析できない場合は ValueError にする"],
#  "引数":{"value":"検査する日付文字列"},
#  "戻り値":"検査済みの日付文字列（そのまま返す）",
#  "エラー":{"ValueError":"文字列でない・形式が違う・実在しない日の場合"}}
def _check_date(value):
    if not isinstance(value, str):
        raise ValueError("日付は文字列（YYYY-MM-DD）で指定してください")
    try:
        # 形式と実在する日かを同時に確かめる
        datetime.date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"日付が正しくありません: {value}")
    return value


# {"責務":{"_check_row":"収穫の1行（作物・量・日付）を検査する"},
#  "処理":["行が長さ3の列か確かめる","作物名が空でない文字列か確かめる","量と日付を検査する"],
#  "引数":{"row":"作物・量・日付の3要素の列","index":"エラー文に出す行番号"},
#  "戻り値":"(作物, 量（float）) の組",
#  "エラー":{"ValueError":"行の形や各要素が不正な場合"}}
def _check_row(row, index):
    # 行は作物・量・日付の3要素でなければならない
    if not isinstance(row, (list, tuple)) or len(row) != 3:
        raise ValueError(f"{index} 行目は（作物, 量, 日付）の3要素で指定してください")
    crop, amount, date = row
    if not isinstance(crop, str) or crop == "":
        raise ValueError(f"{index} 行目の作物名は空でない文字列で指定してください")
    amount = _check_amount(amount, f"{index} 行目の量")
    _check_date(date)
    return crop, amount


# {"責務":{"harvest_by_crop":"収穫の記録を作物ごとに合計し、回数を数える"},
#  "処理":["各行を検査する","作物名の初出順に合計と回数を積み上げる","作物ごとの辞書の列にして返す"],
#  "引数":{"rows":"(作物, 量, 日付) の列"},
#  "戻り値":{"result":"作物ごとの [{crop, total, count}] の列（初出順）"},
#  "エラー":{"ValueError":"rows が列でない・行が不正な場合"}}
def harvest_by_crop(rows):
    if not isinstance(rows, (list, tuple)):
        raise ValueError("rows は列で指定してください")
    # 作物名 -> [合計, 回数] の対応。挿入順（初出順）を保つ辞書を使う
    totals = {}
    for i, row in enumerate(rows, start=1):
        crop, amount = _check_row(row, i)
        if crop not in totals:
            totals[crop] = [0.0, 0]
        totals[crop][0] += amount
        totals[crop][1] += 1
    return [
        {"crop": crop, "total": total, "count": count}
        for crop, (total, count) in totals.items()
    ]
