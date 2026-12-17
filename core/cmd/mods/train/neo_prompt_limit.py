# Neo のプロンプトの文字数が上限内かを判定する純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 上限と同じ文字数は上限以下として ok を True、over を 0 にする
# 判断: length は 0 以上、limit は 1 以上の int だけを受け、bool・負の値・0 の上限は弾く
# 判断: 戻り値は仕様どおり {"ok": bool, "over": int} の 1 つの辞書とし、over は超過文字数（超えなければ 0）

# 整数の引数の型と最小値を確かめる
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが数として不正なので、型の段階で除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int である必要があります")
    # 最小値より小さい値は ValueError にする
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上である必要があります: {value}")


# {"責務":{"check_prompt_length":"プロンプトの文字数が上限以下かを判定し、超過文字数を返す"},
#  "処理":["length を int かつ 0 以上か確かめる","limit を int かつ 1 以上か確かめる","length が limit 以下なら ok True・over 0 を返す","超えていれば ok False・over に超過文字数を入れて返す"],
#  "引数":{"length":"プロンプトの文字数（0 以上の int）","limit":"上限の文字数（1 以上の int）"},
#  "戻り値":"{\"ok\": bool, \"over\": int} の辞書",
#  "副作用":"なし",
#  "エラー":{"TypeError":"length か limit が int でない時（bool を含む）","ValueError":"length が 0 未満、または limit が 1 未満の時"},
#  "補足":["over は length − limit で求める超過文字数"]}
def check_prompt_length(length: int, limit: int) -> dict:
    # 先に両方の引数を確かめ、不正な値は計算に進めない
    _check_int("length", length, 0)
    _check_int("limit", limit, 1)
    # 超過文字数は上限を引いた差
    over = length - limit
    if over <= 0:
        return {"ok": True, "over": 0}
    return {"ok": False, "over": over}
