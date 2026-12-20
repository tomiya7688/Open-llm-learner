# 容量が不足する時に、古い世代を退避先へ移す計画を返す純粋な関数（E07）。ファイルには触れない。
# {"責務":{"module":"世代の一覧と空き容量から、退避先へ移す古い世代の名前を純粋に決める"},
#  "処理":["入力を検査し、不正なら ValueError にする","step の新しい順に並べ、最新 1 件は必ず残す","残りを古い順に選び、空きと選んだ分の合計が need_bytes 以上になるまで移す","足りなければ enough を偽にして、選べるものを全て移す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"外部":"なし"}

# {"責務":{"_check_int":"整数（bool を除く）であることと、下限を確かめる"},
#  "引数":{"value":"検査する値","label":"エラーに出す名前","minimum":"許す最小値"},
#  "エラー":"int でない・bool・minimum 未満は ValueError"}
def _check_int(value, label, minimum):
    # bool は int の部類だが、容量や反復数としては受け付けない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} は int である必要があります")
    if value < minimum:
        raise ValueError(f"{label} は {minimum} 以上である必要があります")


# {"責務":{"plan_evacuation":"容量不足の時に、退避先へ移す古い世代の名前を古い順に決める（ファイルには触れない）"},
#  "処理":["free_bytes・need_bytes を検査する","generations の各要素（name・step・bytes）と name の重複を検査する","step の昇順に並べ、最後（最新）は必ず残す","残りを古い順に取り、空き＋移す分の合計が need_bytes 以上になった時点で止める","合計が足りなければ enough を偽にし、選べるものを全て移す"],
#  "引数":{"generations":"{name: str, step: int, bytes: int} の列（plan_retention の checkpoints と同じ形）","free_bytes":"今の空き容量（int、0 以上）","need_bytes":"必要な空き容量（int、0 以上）"},
#  "戻り値":{"plan":"{move: [name]（古い順）, enough: bool}"},
#  "エラー":{"ValueError":"generations が list でない、要素が dict でない、name が空でない str でない、step・bytes が int でない（bool 不可）、bytes が負、name が重複、free_bytes・need_bytes が int でない・負"},
#  "補足":{"最新保護":"最新 1 件は move に入れない。need_bytes を満たせなくても残す","既に足りる":"空きが need_bytes 以上なら move は空で enough は真","空":"generations が空なら move は空。enough は free_bytes >= need_bytes"}}
def plan_evacuation(generations, free_bytes, need_bytes):
    # 数量の検査
    _check_int(free_bytes, "free_bytes", 0)
    _check_int(need_bytes, "need_bytes", 0)
    if not isinstance(generations, list):
        raise ValueError("generations は list である必要があります")

    # 要素の検査。name の重複は、名前で移す対象を一意に決めるために禁じる
    seen_names = set()
    for index, item in enumerate(generations):
        if not isinstance(item, dict):
            raise ValueError(f"generations[{index}] は dict である必要があります")
        name, step, size = item.get("name"), item.get("step"), item.get("bytes")
        if not isinstance(name, str) or not name:
            raise ValueError(f"generations[{index}].name は空でない str である必要があります")
        _check_int(step, f"generations[{index}].step", 0)
        _check_int(size, f"generations[{index}].bytes", 0)
        if name in seen_names:
            raise ValueError(f"name が重複しています: {name}")
        seen_names.add(name)

    # 空きが既に足りるなら、何も移さない
    if not generations:
        return {"move": [], "enough": free_bytes >= need_bytes}

    # step の昇順（同じ step は入力の後のものを新しいとみなす）。最後の 1 件は最新として残す
    ordered = [item for _, item in sorted(enumerate(generations), key=lambda pair: (pair[1]["step"], pair[0]))]
    candidates = ordered[:-1]

    # 古い順に、空き＋移す分の合計が必要量に届くまで選ぶ
    move = []
    available = free_bytes
    for item in candidates:
        if available >= need_bytes:
            break
        move.append(item["name"])
        available += item["bytes"]

    return {"move": move, "enough": available >= need_bytes}
