# Neo のチェックポイントの残す・捨てる結果（neo_checkpoint_keep.keep_checkpoints の戻り値）を件数と容量で要約する純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: result は "keep" と "drop" の 2 鍵を持つ辞書とし、欠けたら ValueError にする。中身は step（int）のリストに限る
# 判断: checkpoints の各項目は step と bytes を持ち、step は 0 以上・bytes は 0 以上の int とする。step の重複は ValueError にする
# 判断: keep と drop の step が checkpoints に無ければ ValueError にする。keep と drop が重なる step、同じリスト内の重複も ValueError にする
# 判断: checkpoints にあって keep にも drop にも無い step は、要約には入れない（無視する）
# 判断: 空の入力（keep・drop・checkpoints が空）は、件数と容量が全て 0 の要約を返す

from __future__ import annotations


# {"責務":{"_check_int_value":"整数の値の型と最小値を確かめる"},
#  "処理":["bool を除いた int か確かめ、違えば TypeError にする","minimum より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す名前","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["step と bytes の確認に使う"]}
def _check_int_value(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、step や容量としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"_build_bytes_table":"checkpoints を step から bytes へ引く表にし、形と重複を確かめる"},
#  "処理":["checkpoints がリストか確かめ、違えば TypeError にする","各項目が辞書で step と bytes を持つか確かめ、値の型と範囲を確かめる","step が重複していれば ValueError にする","step から bytes への辞書を作って返す"],
#  "引数":{"checkpoints":"{\"step\": 整数, \"bytes\": 整数} の配列"},
#  "戻り値":"step をキー、bytes を値とする辞書",
#  "副作用":"なし（引数は変えない）",
#  "エラー":{"TypeError":"checkpoints がリストでない時、項目が辞書でない時、値が int でない時","ValueError":"必要な鍵が無い時、値が範囲の外の時、step が重複する時"},
#  "補足":["空のリストを渡すと空の辞書を返す"]}
def _build_bytes_table(checkpoints: list[dict]) -> dict:
    # 一覧の型を確かめる
    if not isinstance(checkpoints, list):
        raise TypeError("checkpoints はリストで指定してください")

    table = {}
    for position, item in enumerate(checkpoints):
        label = "checkpoints[" + str(position) + "]"
        if not isinstance(item, dict):
            raise TypeError(label + " は辞書で指定してください")
        for key in ("step", "bytes"):
            if key not in item:
                raise ValueError(label + " に " + key + " がありません")
        _check_int_value(label + ".step", item["step"], 0)
        _check_int_value(label + ".bytes", item["bytes"], 0)

        # step が同じものは、どちらの容量か決められない
        if item["step"] in table:
            raise ValueError("step が重複しています: " + str(item["step"]))
        table[item["step"]] = item["bytes"]
    return table


# {"責務":{"_sum_steps":"step の一覧の容量の合計と、件数を求める"},
#  "処理":["各 step の型と重複を確かめる","各 step を表から引き、無ければ ValueError にする","容量を合計する"],
#  "引数":{"name":"エラー文に出す名前（keep・drop）","steps":"step の一覧","table":"step から bytes への辞書"},
#  "戻り値":"(件数, 合計容量) の tuple",
#  "副作用":"なし",
#  "エラー":{"TypeError":"steps がリストでない時、または step が int でない時（bool を含む）","ValueError":"step が checkpoints に無い時、同じ step が二度ある時"},
#  "補足":["keep と drop の両方に使う"]}
def _sum_steps(name: str, steps: list, table: dict) -> tuple:
    if not isinstance(steps, list):
        raise TypeError("result の " + name + " はリストで指定してください")

    seen = set()
    total = 0
    for step in steps:
        if isinstance(step, bool) or not isinstance(step, int):
            raise TypeError("result の " + name + " の step は整数で指定してください")
        if step in seen:
            raise ValueError("result の " + name + " に step が重複しています: " + str(step))
        if step not in table:
            raise ValueError("step が checkpoints にありません: " + str(step))
        seen.add(step)
        total += table[step]
    return len(steps), total


# {"責務":{"summarize_keep":"残す・捨てる結果を、件数と合計容量の要約にする"},
#  "処理":["result が辞書で keep と drop を持つか確かめる","checkpoints から step と bytes の表を作り、形と重複を確かめる","keep と drop の step を表から引き、件数と合計容量を求める","keep と drop に同じ step があれば ValueError にする","要約の辞書にまとめて返す"],
#  "引数":{"result":"neo_checkpoint_keep.keep_checkpoints の戻り値。{\"keep\": step の配列, \"drop\": step の配列}","checkpoints":"{\"step\": 整数, \"bytes\": 整数} の配列"},
#  "戻り値":{"kept_count":"残す件数","dropped_count":"捨てる件数","kept_bytes":"残す合計容量","dropped_bytes":"捨てる合計容量"},
#  "副作用":"なし（引数は変えない）",
#  "エラー":{"TypeError":"result が辞書でない時、keep・drop がリストでない時、step や値が int でない時","ValueError":"keep・drop の鍵が無い時、step が checkpoints に無い時、重複や重なりがある時、checkpoints の形が不正な時"},
#  "補足":["checkpoints が空で keep・drop も空なら、全て 0 の要約を返す"]}
def summarize_keep(result: dict, checkpoints: list[dict]) -> dict:
    # 結果の辞書の形を確かめる
    if not isinstance(result, dict):
        raise TypeError("result は辞書で指定してください")
    for key in ("keep", "drop"):
        if key not in result:
            raise ValueError("result に " + key + " がありません")

    table = _build_bytes_table(checkpoints)
    kept_count, kept_bytes = _sum_steps("keep", result["keep"], table)
    dropped_count, dropped_bytes = _sum_steps("drop", result["drop"], table)

    # 同じ step を残すと捨てるの両方に入っていれば、結果が矛盾している
    if set(result["keep"]) & set(result["drop"]):
        raise ValueError("keep と drop に同じ step があります")

    return {
        "kept_count": kept_count,
        "dropped_count": dropped_count,
        "kept_bytes": kept_bytes,
        "dropped_bytes": dropped_bytes,
    }
