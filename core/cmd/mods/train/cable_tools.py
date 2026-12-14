# 電線の太さと許容電流の換算（U2315）。必要な電流に足りる最も細い電線の太さを、利用者が渡した表から選ぶ。
# 表は持たず、許容電流の値は利用者が入力する参照値として引数で受ける。計算は Decimal で行い、標準ライブラリだけを使う。
# {"責務":{"module":"必要電流に足りる最も細い電線の太さの選択と、指定した太さで足りるかの確認を行う"},
#  "処理":["_to_pos_dec: 正の有限の数を Decimal にする","_normalize_table: 表を検査して太さの昇順に並べ直す","choose_cable: 必要電流以上の許容電流を持つ最も細い太さを選ぶ","check_cable: 指定した太さの許容電流が必要電流以上かを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
from decimal import Decimal, InvalidOperation

# 利用者が参照値を確認するように促す文言（電気工事の判断は利用者の責任）
_CONFIRM_TEXT = "電気工事の判断は利用者の責任です。必ず規格の表で確認してください。"


# {"責務":{"_to_pos_dec":"正の有限の数を Decimal にする"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","文字列は Decimal として読む","有限でない値と 0 以下の値を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"正の有限の Decimal",
#  "副作用":{},
#  "エラー":{"ValueError":"数でない・bool・有限でない・0 以下の場合"}}
def _to_pos_dec(value, name):
    # bool は int の一種だが、電流や太さとしては意味がないので拒否する
    if isinstance(value, bool):
        raise ValueError(f"{name} は数で指定してください")
    if isinstance(value, Decimal):
        d = value
    elif isinstance(value, int):
        d = Decimal(value)
    elif isinstance(value, float):
        # repr なら 0.1 が 0.1 のまま Decimal になる（二進の誤差が入らない）
        d = Decimal(repr(value))
    elif isinstance(value, str):
        try:
            d = Decimal(value)
        except InvalidOperation:
            raise ValueError(f"{name} を数として読めません") from None
    else:
        raise ValueError(f"{name} は数で指定してください")
    # inf・nan は比較に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    # 電流・太さは 0 以下を許さない
    if d <= 0:
        raise ValueError(f"{name} は正の数で指定してください")
    return d


# {"責務":{"_normalize_table":"電線の表を検査し、太さの昇順に並べ直した新しい一覧を作る"},
#  "処理":["表が空でない一覧か検査する","各行が辞書で size_mm2 と ampacity を持つか検査する","太さと許容電流を正の有限の Decimal にする","太さの昇順に安定ソートする（元の表は変えない）"],
#  "引数":{"table":"[{\"size_mm2\": 数値, \"ampacity\": 数値}] の一覧。並びは昇順でなくてもよい"},
#  "戻り値":"[{\"size\": Decimal, \"ampacity\": Decimal, \"raw_size\": 元の太さ, \"raw_ampacity\": 元の許容電流}] を太さの昇順に並べた一覧",
#  "副作用":{},
#  "エラー":{"ValueError":"表が空・一覧でない・行が辞書でない・項目が無い・数でない・0 以下の値がある場合"}}
def _normalize_table(table):
    # 表は一覧でなければならない
    if not isinstance(table, (list, tuple)):
        raise ValueError("電線の表は一覧で指定してください")
    # 表が空では選べないので拒否する
    if len(table) == 0:
        raise ValueError("電線の表が空です")
    rows = []
    for index, row in enumerate(table):
        # 各行は太さと許容電流を持つ辞書でなければならない
        if not isinstance(row, dict):
            raise ValueError(f"表の{index + 1}行目は辞書で指定してください")
        if "size_mm2" not in row or "ampacity" not in row:
            raise ValueError(f"表の{index + 1}行目に size_mm2 と ampacity が必要です")
        size = _to_pos_dec(row["size_mm2"], f"表の{index + 1}行目の太さ")
        amp = _to_pos_dec(row["ampacity"], f"表の{index + 1}行目の許容電流")
        rows.append({"size": size, "ampacity": amp,
                     "raw_size": row["size_mm2"], "raw_ampacity": row["ampacity"]})
    # 太さの昇順に並べ直す（同じ太さは表の元の順を保つ）
    rows.sort(key=lambda r: r["size"])
    return rows


# {"責務":{"choose_cable":"必要電流以上の許容電流を持つ、最も細い太さを選ぶ"},
#  "処理":["必要電流を正の数として検査する","表を検査して太さの昇順に並べ直す","先頭から順に許容電流が必要電流以上の行を探す","見つけた行の太さと許容電流と表示文を返す"],
#  "引数":{"required_amps":"必要な電流（A）。正の数","table":"[{\"size_mm2\": 数値, \"ampacity\": 数値}] の一覧。許容電流は利用者が入力する参照値"},
#  "戻り値":{"size_mm2":"選んだ太さ（表の値）","ampacity":"選んだ太さの許容電流（表の値）","display":"選んだ太さと必要電流を並べた日本語の1行の表示文（参照値の確認を促す文言を含む）"},
#  "副作用":{},
#  "エラー":{"ValueError":"必要電流が 0 以下、表が空、太さ・許容電流が 0 以下、どの太さも足りない（「足りません」を含む）場合"}}
def choose_cable(required_amps, table):
    # 必要な電流を検査する
    required = _to_pos_dec(required_amps, "必要な電流")
    rows = _normalize_table(table)
    # 太さの細い順に見て、最初に足りる行が最も細い太さになる
    for row in rows:
        if row["ampacity"] >= required:
            display = (f"{row['raw_size']} mm² は許容電流 {row['raw_ampacity']} A で、"
                       f"必要な {required_amps} A を満たします。{_CONFIRM_TEXT}")
            return {"size_mm2": row["raw_size"], "ampacity": row["raw_ampacity"], "display": display}
    # どの太さも足りない時は、その旨を明記して拒否する
    largest = rows[-1]
    raise ValueError(
        f"表のどの太さも足りません（必要な {required_amps} A に対し、最大の {largest['raw_size']} mm² は "
        f"許容電流 {largest['raw_ampacity']} A です）。{_CONFIRM_TEXT}"
    )


# {"責務":{"check_cable":"指定した太さで必要電流に足りるかを確かめる"},
#  "処理":["必要電流を正の数として検査する","表を検査する","指定した太さと一致する行を探す（表に無い太さは拒否する）","許容電流が必要電流以上かを判定して表示文を作る"],
#  "引数":{"size_mm2":"確かめる太さ。表に載っている値","required_amps":"必要な電流（A）。正の数","table":"[{\"size_mm2\": 数値, \"ampacity\": 数値}] の一覧"},
#  "戻り値":{"ok":"許容電流が必要電流以上なら True","ampacity":"指定した太さの許容電流（表の値）","display":"判定結果を並べた日本語の1行の表示文（参照値の確認を促す文言を含む）"},
#  "副作用":{},
#  "エラー":{"ValueError":"必要電流・太さが 0 以下や数でない、表が不正、指定した太さが表に無い場合"}}
def check_cable(size_mm2, required_amps, table):
    # 指定の太さと必要電流を検査する
    size = _to_pos_dec(size_mm2, "太さ")
    required = _to_pos_dec(required_amps, "必要な電流")
    rows = _normalize_table(table)
    # 表から指定の太さの行を探す（太さは数として比べる）
    for row in rows:
        if row["size"] == size:
            ok = row["ampacity"] >= required
            verdict = "足ります" if ok else "足りません"
            display = (f"{row['raw_size']} mm² は許容電流 {row['raw_ampacity']} A で、"
                       f"必要な {required_amps} A に{verdict}。{_CONFIRM_TEXT}")
            return {"ok": ok, "ampacity": row["raw_ampacity"], "display": display}
    # 表に無い太さは判定の根拠が無いので拒否する
    raise ValueError(f"指定の {size_mm2} mm² は表にありません")
