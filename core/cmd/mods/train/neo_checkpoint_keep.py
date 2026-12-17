# Neo のチェックポイントを、件数と合計容量の上限に合わせて残すものと捨てるものに分ける純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 新しい step の順に見て、件数が max_count 未満で、合計容量が max_bytes 以内なら残す
# 判断: 最新の 1 件は、容量を超えても必ず残す（残す件数には数える）
# 判断: 容量に入らないものは飛ばし、その後の古いものを続けて試す（止めない）
# 判断: step が重複するものは、どれを残すかが決まらないためエラーにする
# 判断: keep と drop はどちらも step の昇順で返す

# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["keep_checkpoints の件数と容量、各項目の値の確認に使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、件数や容量としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"keep_checkpoints":"チェックポイントを新しい順に見て、件数と合計容量の上限の中で残すものと捨てるものを分ける"},
#  "処理":["max_count と max_bytes の型と値を確かめる","checkpoints がリストか、各項目が step と bytes を持つ辞書か確かめる","step と bytes の型と値を確かめ、step の重複を弾く","step の降順に並べ、最新の 1 件は必ず残す","残りは件数と合計容量の両方に入るものだけ残す","残らなかったものを drop に入れ、keep と drop を昇順にして返す"],
#  "引数":{"checkpoints":"{\"step\": 整数, \"bytes\": 整数} の配列","max_count":"残す最大件数（1 以上の整数）","max_bytes":"残す合計容量の上限（0 以上の整数）"},
#  "戻り値":{"keep":"残す step の配列（昇順）","drop":"捨てる step の配列（昇順）"},
#  "副作用":"なし（引数の配列や辞書は変えない）",
#  "エラー":{"TypeError":"checkpoints がリストでない、項目が辞書でない、値が int でない時","ValueError":"必要な項目が無い、値が負、step が重複、max_count が 1 未満、max_bytes が負の時"},
#  "補足":["checkpoints が空なら keep も drop も空になる","容量に入らないものを飛ばしても、件数の上限は守る"]}
def keep_checkpoints(checkpoints: list, max_count: int, max_bytes: int) -> dict:
    # 上限の型と値を確かめる
    _check_int("max_count", max_count, 1)
    _check_int("max_bytes", max_bytes, 0)

    # 一覧と各項目の形を確かめる
    if not isinstance(checkpoints, list):
        raise TypeError("checkpoints はリストで指定してください")
    seen_steps = set()
    for position, item in enumerate(checkpoints):
        label = "checkpoints[" + str(position) + "]"
        if not isinstance(item, dict):
            raise TypeError(label + " は辞書で指定してください")
        for key in ("step", "bytes"):
            if key not in item:
                raise ValueError(label + " に " + key + " がありません")
        _check_int(label + ".step", item["step"], 0)
        _check_int(label + ".bytes", item["bytes"], 0)

        # step が同じものは、どれを残すか決められない
        if item["step"] in seen_steps:
            raise ValueError("step が重複しています: " + str(item["step"]))
        seen_steps.add(item["step"])

    # 新しい step の順に並べる
    newest_first = sorted(checkpoints, key=lambda item: item["step"], reverse=True)

    # 残す step と、残した合計容量
    keep_steps = set()
    kept_bytes = 0
    for position, item in enumerate(newest_first):
        # 最新の 1 件は、容量を超えても必ず残す
        if position == 0:
            keep_steps.add(item["step"])
            kept_bytes += item["bytes"]
            continue

        # 件数と合計容量の両方に入る時だけ残す。入らなければ飛ばして次を試す
        if len(keep_steps) < max_count and kept_bytes + item["bytes"] <= max_bytes:
            keep_steps.add(item["step"])
            kept_bytes += item["bytes"]

    # 残らなかった step
    drop_steps = [item["step"] for item in newest_first if item["step"] not in keep_steps]

    return {"keep": sorted(keep_steps), "drop": sorted(drop_steps)}
