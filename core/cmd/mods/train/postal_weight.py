# 郵便物の重さ（グラム）から料金区分（区分名と料金）を求める純粋な関数。
# 区分表は呼び出し側が渡す。ファイルやネットワークには触れず、不正な入力は ValueError で止める。


# {"責務":"重さが 0 以上の整数であることを確かめる",
#  "処理":["bool を拒否する","int でなければ拒否する","負の値を拒否する"],
#  "引数":{"grams":"検査する重さ（グラム）"},
#  "戻り値":{"int":"検査した重さ"},
#  "エラー":{"ValueError":"整数でない、bool、または負の場合"},
#  "副作用":{}}
def _check_grams(grams):
    # bool は int の一種だが、重さとしては扱わない
    if isinstance(grams, bool) or not isinstance(grams, int):
        raise ValueError("重さは整数のグラムで指定してください")
    if grams < 0:
        raise ValueError("重さは 0 以上で指定してください")
    return grams


# {"責務":"区分表が設計どおり（空でない、各項目が正しい、max_g が重複なく昇順）であることを確かめる",
#  "処理":["表が空でない list であることを確かめる","各項目の name・max_g・任意の fee を検査する","max_g が前の項目より大きいことを確かめる"],
#  "引数":{"table":"区分表（name・max_g・任意で fee を持つ dict の list）"},
#  "戻り値":{"None":"検査に通った場合は何も返さない"},
#  "エラー":{"ValueError":"表・項目・名前・max_g・fee が不正、または max_g が重複・非昇順の場合"},
#  "副作用":{}}
def _check_table(table):
    if not isinstance(table, list) or not table:
        raise ValueError("区分表は空でない list で指定してください")
    previous = None
    for entry in table:
        if not isinstance(entry, dict):
            raise ValueError("区分表の各項目は dict で指定してください")
        if "name" not in entry or "max_g" not in entry:
            raise ValueError("区分表の各項目には name と max_g が必要です")
        name = entry["name"]
        if not isinstance(name, str) or not name:
            raise ValueError("区分名は空でない文字列で指定してください")
        max_g = entry["max_g"]
        if isinstance(max_g, bool) or not isinstance(max_g, int) or max_g < 0:
            raise ValueError("max_g は 0 以上の整数で指定してください")
        # 料金は任意。ある場合は 0 以上の数であることを確かめる
        if "fee" in entry:
            fee = entry["fee"]
            if isinstance(fee, bool) or not isinstance(fee, (int, float)) or fee < 0:
                raise ValueError("fee は 0 以上の数で指定してください")
        # 重複・非昇順は、区分の境目が決まらないので拒否する
        if previous is not None and max_g <= previous:
            raise ValueError("max_g は重複せず昇順に並べてください")
        previous = max_g


# {"責務":"重さが入る料金区分の名前と料金を返す",
#  "処理":["重さを検査する","区分表を検査する","小さい順に、重さが max_g 以下の最初の区分を選ぶ","区分の fee を取り出す（無ければ None）"],
#  "引数":{"grams":"重さ（グラム、0 以上の整数）","table":"区分表（name・max_g の昇順 list、fee は任意）"},
#  "戻り値":{"dict":"{\"class\": 区分名, \"fee\": 料金または None}"},
#  "エラー":{"ValueError":"重さ・区分表が不正、または重さが最大の max_g を超える場合"},
#  "副作用":{}}
def weight_class(grams, table):
    g = _check_grams(grams)
    _check_table(table)
    for entry in table:
        if g <= entry["max_g"]:
            # fee が無い区分は None を返す
            return {"class": entry["name"], "fee": entry.get("fee")}
    raise ValueError("重さが区分表の最大値を超えています")
