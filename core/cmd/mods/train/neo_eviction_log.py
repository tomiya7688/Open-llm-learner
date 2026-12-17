# 退避（eviction）のイベント列を集計する純粋な関数。標準ライブラリのみ。ファイル I/O やネットワークは使わない。
# 判断: 各イベントは layer と bytes を必須にし、余分なキーは無視する
# 判断: layers は重複を除いて昇順に並べる
# 判断: layer は 0 以上の整数とし、負の値は ValueError にする（層の番号として成り立たないため）
# 判断: 空のイベント列は正常な入力とし、件数 0・合計 0・層は空の list を返す


# {"責務":{"summarize_evictions":"退避イベントの件数・合計バイト数・退避が起きた層の一覧を求める"},
#  "処理":["events が list か確かめる","各イベントを検査する（dict・必須キー・型・値）","件数を list の長さとして数える","bytes の合計を求める","layer を重複なしの昇順の list にする","件数・合計・層の一覧を辞書にまとめる"],
#  "引数":{"events":"退避イベントの辞書の list。各イベントは layer(int, 0 以上) と bytes(int, 0 以上) を持つ"},
#  "戻り値":{"count":"イベントの件数","total_bytes":"退避されたバイト数の合計","layers":"退避が起きた層の番号（重複なし・昇順）"},
#  "副作用":"なし（引数の list と辞書は変えない）",
#  "エラー":{"TypeError":"events が list でない、イベントが dict でない、または値の型が違う時","ValueError":"必須キーが欠けた、bytes が負、または layer が負の時"},
#  "補足":["空の list は count 0、total_bytes 0、layers [] を返す","bool は int として扱わない"]}
def summarize_evictions(events):
    # events が list か確かめる
    if not isinstance(events, list):
        raise TypeError("events は list で指定してください")

    # 集計の前に全イベントを検査し、不正なものが 1 つでもあれば止める
    for number, event in enumerate(events, start=1):
        _validate_event(event, number)

    # 件数は list の長さと同じ
    count = len(events)
    # 退避したバイト数を合計する
    total_bytes = sum(event["bytes"] for event in events)
    # 同じ層が何度出ても 1 回だけ数えるため集合にしてから昇順に並べる
    layers = sorted({event["layer"] for event in events})

    return {"count": count, "total_bytes": total_bytes, "layers": layers}


# {"責務":{"_validate_event":"1 つの退避イベントが辞書で、必須キーと型・値の条件を満たすかを確かめる"},
#  "処理":["イベントが dict か確かめる","layer と bytes の両方があるか確かめる","layer と bytes が int（bool を除く）か確かめる","layer と bytes が 0 以上か確かめる"],
#  "引数":{"event":"確かめるイベントの辞書","number":"エラー文に書くイベントの番号（1 から数える）"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"イベントが dict でない、または値の型が違う時","ValueError":"必須キーが欠けた、または layer か bytes が負の時"},
#  "補足":["余分なキーは確かめない"]}
def _validate_event(event, number):
    # イベントが dict でなければキーの有無を確かめられない
    if not isinstance(event, dict):
        raise TypeError("イベント {} は dict で指定してください".format(number))

    # 必須キーの欠落を先に報告する
    for key in ("layer", "bytes"):
        if key not in event:
            raise ValueError("イベント {} に必須キーがありません: {}".format(number, key))

    layer = event["layer"]
    size = event["bytes"]
    # bool は int の一種だが、層やバイト数としては意味が無いので型違いにする
    if isinstance(layer, bool) or not isinstance(layer, int):
        raise TypeError("イベント {} の layer は int で指定してください".format(number))
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError("イベント {} の bytes は int で指定してください".format(number))

    # 値の範囲は型の確認の後に見る
    if layer < 0:
        raise ValueError("イベント {} の layer は 0 以上にしてください".format(number))
    if size < 0:
        raise ValueError("イベント {} の bytes は 0 以上にしてください".format(number))
