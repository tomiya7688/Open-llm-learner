# Issue #151 の階層メモリ。レベルごとに容量を持ち、溢れた項目を下のレベルへ送る純粋関数の集まり
# 標準ライブラリのみを使う。学習もファイルも通信もしない
# メモリは dict で、"levels"（容量のリスト）と "items"（{"key","level","tick"} のリスト）を持つ


# {"責務":"容量のリストを検証し、空のメモリ dict を作る","処理":["levels が list か検査する","空でないことを確かめる","各容量が 1 以上の int で bool でないか検査する","levels と空の items を持つ dict を返す"],"引数":{"levels":"各レベルの容量を並べた整数のリスト（各要素 1 以上）"},"戻り値":"{\"levels\": 容量のリストの複製, \"items\": []} の dict","エラー":"levels が list でなければ TypeError。空・不正な容量は ValueError（日本語）"}
def new_memory(levels: list) -> dict:
    # 容量リストは list だけを受け付ける
    if not isinstance(levels, list):
        raise TypeError("levels は list にしてください")
    # 階層が無いメモリは作れない
    if len(levels) == 0:
        raise ValueError("levels は 1 つ以上必要です")
    # 容量は 1 以上の整数だけを認める（bool は int の部分型なので除外する）
    for index, capacity in enumerate(levels):
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise ValueError(f"levels[{index}] は整数にしてください")
        if capacity < 1:
            raise ValueError(f"levels[{index}] は 1 以上にしてください")
    return {"levels": list(levels), "items": []}


# {"責務":"メモリ dict の構造が正しいか検査する","処理":["mem が dict か確かめる","levels と items が揃っているか確かめる","各項目の key・level・tick の型と範囲を確かめる"],"引数":{"mem":"検査対象のメモリ dict"},"戻り値":"なし（問題があれば例外を送出する）","エラー":"mem が dict でなければ TypeError。構造の欠落や不正は ValueError（日本語）"}
def _check_memory(mem: dict) -> None:
    # 辞書以外は構造を持たない
    if not isinstance(mem, dict):
        raise TypeError("mem は dict にしてください")
    for name in ("levels", "items"):
        if name not in mem:
            raise ValueError(f"'{name}' がありません")
    # 容量リストが壊れていれば以降の判定が狂うので先に確かめる
    new_memory(mem["levels"])
    level_count = len(mem["levels"])
    for index, item in enumerate(mem["items"]):
        if not isinstance(item, dict):
            raise ValueError(f"items[{index}] は dict にしてください")
        for name in ("key", "level", "tick"):
            if name not in item:
                raise ValueError(f"items[{index}] に '{name}' がありません")
        if not isinstance(item["key"], str):
            raise ValueError(f"items[{index}].key は文字列にしてください")
        level = item["level"]
        if isinstance(level, bool) or not isinstance(level, int):
            raise ValueError(f"items[{index}].level は整数にしてください")
        if level < 0 or level >= level_count:
            raise ValueError(f"items[{index}].level がレベルの範囲外です")
        tick = item["tick"]
        if isinstance(tick, bool) or not isinstance(tick, int):
            raise ValueError(f"items[{index}].tick は整数にしてください")


# {"責務":"溢れたレベルから最も古い項目を下のレベルへ送り、最後のレベルからは捨てる","処理":["各レベルの項目を tick の小さい順（同点は key 順）に並べる","容量を超えた分だけ先頭（最も古い項目）を次のレベルへ移す","最後のレベルからあふれた項目は捨てる","下位へ移した項目は次のレベルの判定で再び確かめる"],"引数":{"items":"項目 dict のリスト（書き換えない複製を渡すこと）","levels":"各レベルの容量のリスト"},"戻り値":"溢れを解消した項目 dict のリスト（新しいリスト）","エラー":"内部関数のため例外は送出しない。呼び出し側で検証済みの値を渡す"}
def _settle(items: list, levels: list) -> list:
    # 下のレベルへ送る処理を上のレベルから順に行う
    for level in range(len(levels)):
        # このレベルの項目を古い順に並べる（tick が同じなら key の辞書順）
        here = sorted(
            (item for item in items if item["level"] == level),
            key=lambda item: (item["tick"], item["key"]),
        )
        # 容量を超えた分を先頭（最も古い項目）から押し出す
        overflow = len(here) - levels[level]
        for item in here[:max(overflow, 0)]:
            # 最後のレベルからあふれた項目は捨てる
            if level + 1 >= len(levels):
                items = [other for other in items if other is not item]
            else:
                item["level"] = level + 1
    return items


# {"責務":"key を最上位レベルへ入れ、溢れを下位へ送った新しいメモリ dict を返す","処理":["mem を検査する","既存の key なら tick を更新しレベルは保つ","新しい key なら level 0 に追加する","_settle で溢れを下位へ送り、最後のレベルからは捨てる"],"引数":{"mem":"new_memory または前回の store の戻り値","key":"格納する文字列の鍵","tick":"この利用の時刻を表す整数（大きいほど新しい）"},"戻り値":"更新後のメモリ dict（入力は変更しない）","エラー":"mem の構造不正は ValueError・TypeError。key が文字列でなければ TypeError。tick が整数でなければ TypeError（いずれも日本語）"}
def store(mem: dict, key: str, tick: int) -> dict:
    # 検査を先に済ませ、不正な入力で中途半端な結果を作らない
    _check_memory(mem)
    if not isinstance(key, str):
        raise TypeError("key は文字列にしてください")
    if isinstance(tick, bool) or not isinstance(tick, int):
        raise TypeError("tick は整数にしてください")
    # 入力を変更しないよう、項目を複製してから扱う
    items = [dict(item) for item in mem["items"]]
    levels = list(mem["levels"])
    found = [item for item in items if item["key"] == key]
    if found:
        # 既存の鍵は時刻だけ更新し、レベルは保つ
        found[0]["tick"] = tick
    else:
        # 新しい鍵は最上位（level 0）に入れる
        items.append({"key": key, "level": 0, "tick": tick})
    settled = _settle(items, levels)
    return {"levels": levels, "items": settled}


# {"責務":"key が格納されているレベルを求める","処理":["mem を検査する","key が一致する項目を探す","見つかればそのレベルを、無ければ None を返す"],"引数":{"mem":"メモリ dict","key":"探す文字列の鍵"},"戻り値":"格納されているレベルの整数、無ければ None","エラー":"mem の構造不正は ValueError・TypeError。key が文字列でなければ TypeError（日本語）"}
def lookup(mem: dict, key: str):
    # 構造と鍵の型を先に確かめる
    _check_memory(mem)
    if not isinstance(key, str):
        raise TypeError("key は文字列にしてください")
    # 一致する項目のレベルを返す。無ければ None
    for item in mem["items"]:
        if item["key"] == key:
            return item["level"]
    return None


# {"責務":"命中数と参照数から命中率を小数第4位で丸めて返す","処理":["hits と lookups が bool でない整数か確かめる","lookups が 1 以上か確かめる","0 以上 lookups 以下の hits か確かめる","hits を lookups で割り小数第4位で丸める"],"引数":{"hits":"命中した回数（0 以上 lookups 以下の整数）","lookups":"参照した回数（1 以上の整数）"},"戻り値":"命中率（0.0 以上 1.0 以下、小数第4位まで）の float","エラー":"整数でない場合は TypeError。範囲外の値は ValueError（日本語）"}
def hit_rate(hits: int, lookups: int) -> float:
    # bool は整数として扱わない
    for name, value in (("hits", hits), ("lookups", lookups)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は整数にしてください")
    if lookups < 1:
        raise ValueError("lookups は 1 以上にしてください")
    if hits < 0 or hits > lookups:
        raise ValueError("hits は 0 以上 lookups 以下にしてください")
    return round(hits / lookups, 4)
