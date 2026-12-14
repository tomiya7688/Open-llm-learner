# 粉と水の割合の換算（U2314）。粉の量を 100％ とした各材料の割合（ベーカーズパーセント）の算出と、目標の総量からの量の換算を行う。
# 割合は小数第1位まで ROUND_HALF_UP で丸める。計算は Decimal で行い、標準ライブラリだけを使う。
# {"責務":{"module":"ベーカーズパーセントの算出と、目標の総量からの材料の量の換算を行う"},
#  "処理":["_to_dec: 数値を検査して Decimal にする","_to_pos_dec: 正の値を要求する","_to_nonneg_dec: 0 以上の値を要求する","_check_name: 材料名が空でない文字列か検査する","ratios: 粉の量を基準に各材料の割合を求め、表示文を作る","scale_to_total: 割合の合計で割って目標の総量から各材料の量を求める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

# 出力の小数の桁（小数第1位）
_QUANT = Decimal("0.1")

# 粉の割合（基準）。ベーカーズパーセントでは常に 100％
_FLOUR_PERCENT = 100

# 粉を指す材料名（scale_to_total で必須）
_FLOUR_NAME = "粉"


# {"責務":{"_to_dec":"数値を検査して Decimal にする"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","有限でない値を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない（inf や nan）場合"}}
def _to_dec(value, name):
    # bool は int の一種だが、量としては意味がないので拒否する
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
    # inf・nan は計算や比較に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    return d


# {"責務":{"_to_pos_dec":"0 より大きい有限の数を Decimal にする"},
#  "処理":["_to_dec で数として検査する","0 以下の値を拒否する"],
#  "引数":{"value":"数として扱える値","name":"エラー文に出す項目名"},
#  "戻り値":"正の有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない・0 以下の場合"}}
def _to_pos_dec(value, name):
    d = _to_dec(value, name)
    # 粉の量や割合は 0 を許さない（割る数になるため）
    if d <= 0:
        raise ValueError(f"{name} は正の数で指定してください")
    return d


# {"責務":{"_to_nonneg_dec":"0 以上の有限の数を Decimal にする"},
#  "処理":["_to_dec で数として検査する","負の値を拒否する"],
#  "引数":{"value":"数として扱える値","name":"エラー文に出す項目名"},
#  "戻り値":"0 以上の有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない・負の値の場合"}}
def _to_nonneg_dec(value, name):
    d = _to_dec(value, name)
    # 材料の量は負にならないので拒否する
    if d < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return d


# {"責務":{"_check_name":"材料名が空でない文字列であることを確かめる"},
#  "処理":["文字列でない値を拒否する","前後の空白を除いた結果が空の値を拒否する"],
#  "引数":{"name":"検査する材料名","label":"エラー文に出す項目名"},
#  "戻り値":"検査を通った材料名（前後の空白を除いたもの）",
#  "エラー":{"ValueError":"文字列でない・空の材料名の場合"}}
def _check_name(name, label):
    # 材料名は文字列でなければならない
    if not isinstance(name, str):
        raise ValueError(f"{label} は文字列で指定してください")
    stripped = name.strip()
    # 空の名前は表示にも辞書の鍵にも使えないので拒否する
    if stripped == "":
        raise ValueError(f"{label} は空にできません")
    return stripped


# {"責務":{"ratios":"粉の量を基準（100％）に、各材料の割合（％）と表示文を求める"},
#  "処理":["粉の量を正の数として検査する","各材料の名前と量を検査する","材料の量を粉の量で割って 100 を掛け、小数第1位まで ROUND_HALF_UP で丸める","割合を並べた表示文を作る"],
#  "引数":{"flour_g":"粉の量（g）。正の数","ingredients":"[{\"name\": 材料名, \"grams\": 量（g）}] の一覧。量は 0 以上"},
#  "戻り値":{"flour_percent":"粉の割合（常に 100）","items":"[{\"name\", \"percent\"}] 材料ごとの割合（％）","display":"割合を並べた日本語の1行の表示文"},
#  "副作用":{},
#  "エラー":{"ValueError":"粉の量が 0 以下、材料の量が負、数でない値、材料名が空の場合"}}
def ratios(flour_g, ingredients):
    # 粉の量は基準なので正の数だけを受ける
    flour = _to_pos_dec(flour_g, "粉の量")
    items = []
    parts = []
    for index, ing in enumerate(ingredients):
        # 材料は name と grams を持つ辞書でなければならない
        if not isinstance(ing, dict):
            raise ValueError(f"材料{index + 1}は辞書で指定してください")
        # 材料の名前と量を取り出して検査する
        name = _check_name(ing.get("name"), f"材料{index + 1}の名前")
        grams = _to_nonneg_dec(ing.get("grams"), f"{name}の量")
        # 割合 = 材料の量 ÷ 粉の量 × 100（小数第1位まで四捨五入）
        percent = (grams / flour * 100).quantize(_QUANT, rounding=ROUND_HALF_UP)
        items.append({"name": name, "percent": percent})
        parts.append(f"{name} {percent}％")
    # 基準の粉を先頭に付けて表示文を作る
    display = "、".join([f"{_FLOUR_NAME} {_FLOUR_PERCENT}％"] + parts)
    return {"flour_percent": _FLOUR_PERCENT, "items": items, "display": display}


# {"責務":{"scale_to_total":"ベーカーズパーセントから、目標の総量に合う各材料の量（g）を求める"},
#  "処理":["割合の辞書を検査する（粉が必須・割合は正の数）","割合の合計を求める","各材料の量を 総量 × 割合 ÷ 合計 で求め、小数第1位まで ROUND_HALF_UP で丸める"],
#  "引数":{"percents":"{\"粉\": 100, \"水\": 70, ...} の辞書。粉を 100 とする割合で、粉は必須、割合は正の数","total_g":"目標の総量（g）。正の数"},
#  "戻り値":"{材料名: 量（g）の Decimal} の辞書。入力の順を保つ",
#  "副作用":{},
#  "エラー":{"ValueError":"粉が無い、割合が 0 以下、総量が 0 以下、数でない値、材料名が空の場合"}}
def scale_to_total(percents, total_g):
    # 粉が無いと基準が決まらないので拒否する
    if not isinstance(percents, dict) or _FLOUR_NAME not in percents:
        raise ValueError(f"割合の辞書に「{_FLOUR_NAME}」が必要です")
    total = _to_pos_dec(total_g, "総量")
    # 名前と割合を検査して、合計を求める
    checked = {}
    for name, pct in percents.items():
        key = _check_name(name, "材料名")
        checked[key] = _to_pos_dec(pct, f"{key}の割合")
    total_pct = sum(checked.values(), Decimal("0"))
    # 割合の比で総量を配分する（割合の合計が 100 でなくても比として扱う）
    result = {}
    for key, pct in checked.items():
        result[key] = (total * pct / total_pct).quantize(_QUANT, rounding=ROUND_HALF_UP)
    return result
