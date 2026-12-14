# 音量の数値の説明（U2309）。デシベル値を、利用者が渡した帯の表で説明文に直す。
# 帯の表は持たず、引数で受ける。計算は Decimal で行う。標準ライブラリだけを使う。
# {"責務":{"module":"音量（dB）を利用者が渡した帯の表で説明し、二つの値の差を求める"},
#  "処理":["_to_dec: 数値を検査して Decimal にする","_check_bands: 帯の表（空・昇順・label）を検査する","_pick_band: db 以下で最初に当たる帯を選ぶ（範囲外は最後の帯）","describe_level: 値と帯の説明を1つの表示文にする","compare_levels: 二つの値の差（a - b）と、それぞれの説明を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
from decimal import Decimal, InvalidOperation


# {"責務":{"_to_dec":"数値を検査して Decimal にする"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","有限でない値を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない（inf や nan）場合"}}
def _to_dec(value, name):
    # bool は int の一種だが、音量の値としては意味がないので拒否する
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
    # inf・nan は比較や説明に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    return d


# {"責務":{"_check_bands":"帯の表を検査し、検査済みの (max_db, label) の並びを返す"},
#  "処理":["list か tuple であることを確かめる","空の表を拒否する","各帯が dict で max_db（有限の数）と label（空でない文字列）を持つことを確かめる","max_db が厳密な昇順であることを確かめる"],
#  "引数":{"bands":"[{\"max_db\": 数値, \"label\": \"説明\"}] の並び（max_db の昇順）"},
#  "戻り値":"[(Decimal の max_db, label の文字列), ...]",
#  "エラー":{"ValueError":"表が空・list でない・帯の形式が不正・label が空・max_db が昇順でない場合"}}
def _check_bands(bands):
    # 表は list か tuple で受ける
    if not isinstance(bands, (list, tuple)):
        raise ValueError("bands は list で指定してください")
    # 帯が1つもなければ説明できない
    if len(bands) == 0:
        raise ValueError("bands は空にできません")
    checked = []
    for i, band in enumerate(bands):
        if not isinstance(band, dict) or "max_db" not in band or "label" not in band:
            raise ValueError(f"bands[{i}] は max_db と label を持つ dict で指定してください")
        max_db = _to_dec(band["max_db"], f"bands[{i}].max_db")
        label = band["label"]
        # 説明は空でない文字列に限る（空白だけも空とみなす）
        if not isinstance(label, str) or label.strip() == "":
            raise ValueError(f"bands[{i}].label は空でない文字列で指定してください")
        # 前の帯より大きい値でなければ、表の順序が崩れている
        if checked and max_db <= checked[-1][0]:
            raise ValueError("bands は max_db の厳密な昇順で指定してください")
        checked.append((max_db, label))
    return checked


# {"責務":{"_pick_band":"値に当たる帯の説明を選ぶ"},
#  "処理":["max_db 以下で最初に当たる帯の label を返す","どの帯にも当たらない値は最後の帯として扱う"],
#  "引数":{"value":"検査済みの Decimal の値","checked":"_check_bands の戻り値"},
#  "戻り値":"帯の label の文字列",
#  "副作用":{},
#  "エラー":{}}
def _pick_band(value, checked):
    for max_db, label in checked:
        # 境界の値は、その帯に含める（db 以下）
        if value <= max_db:
            return label
    # 最後の帯の max_db を超える値は、最後の帯として扱う
    return checked[-1][1]


# {"責務":{"_fmt":"数値を桁区切りなしの固定小数の文字列にする（末尾の 0 は除く）"},
#  "処理":["normalize で末尾の 0 を除く","指数表記にならない固定小数の形で返す"],
#  "引数":{"value":"整形する Decimal"},
#  "戻り値":"表示用の文字列",
#  "エラー":{}}
def _fmt(value):
    # 指数表記（1E+2 など）にならないよう固定小数の形で出す
    text = format(value.normalize(), "f")
    # 0 の正規化で「-0」になる場合は「0」に直す
    return "0" if text in ("-0", "") else text


# {"責務":{"describe_level":"デシベル値を帯の表で説明し、表示用の1行を作る"},
#  "処理":["db を有限の数と検査する","bands を検査する","db 以下で最初に当たる帯の label を選ぶ","「値 dB: 説明」の表示文を作る"],
#  "引数":{"db":"デシベル値（有限の数）","bands":"[{\"max_db\": 数値, \"label\": \"説明\"}]（max_db の厳密な昇順）"},
#  "戻り値":{"db":"検査済みの値（Decimal）","label":"当たった帯の説明","display":"「値 dB: 説明」の1行"},
#  "副作用":{},
#  "エラー":{"ValueError":"db が数でない・有限でない場合、または bands が空・昇順でない・label が空の場合"},
#  "補足":["帯の表は持たず、引数で受ける","どの帯にも当たらない値は最後の帯として扱う"]}
def describe_level(db, bands):
    # 値と表を検査する（不正は ValueError）
    value = _to_dec(db, "db")
    checked = _check_bands(bands)
    label = _pick_band(value, checked)
    # 利用者が確かめやすい1行の表示文
    return {"db": value, "label": label, "display": f"{_fmt(value)} dB: {label}"}


# {"責務":{"compare_levels":"二つのデシベル値の差（a - b）と、それぞれの説明を返す"},
#  "処理":["a と b をそれぞれ describe_level で検査し説明する","差 = a - b を Decimal で求める"],
#  "引数":{"a":"比べる側のデシベル値","b":"基準側のデシベル値","bands":"describe_level と同じ帯の表"},
#  "戻り値":{"diff_db":"a - b（Decimal、dB）","a":"a の describe_level の結果","b":"b の describe_level の結果"},
#  "副作用":{},
#  "エラー":{"ValueError":"a・b・bands のいずれかが不正な場合（describe_level と同じ）"},
#  "補足":["差の符号は a が大きければ正、小さければ負になる"]}
def compare_levels(a, b, bands):
    # 両方を説明する（検査もここで行われる）
    level_a = describe_level(a, bands)
    level_b = describe_level(b, bands)
    # 差は a から b を引いた値（dB）
    return {"diff_db": level_a["db"] - level_b["db"], "a": level_a, "b": level_b}
