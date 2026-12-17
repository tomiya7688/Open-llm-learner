# Neo の VRAM 枠へのオフロード予定（neo_offload_schedule の戻り値）を要約する純粋な関数。読み込み数・追い出し数・使用回数・VRAM の使用割合を返す。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 使用割合（vram_use_ratio）は簡易式にする。読み込み数が vram_slots 未満なら 1.0、それ以外は 読み込み数 ÷（読み込み数 + 追い出し数）を小数第 4 位に丸める
# 判断: 使用回数（steps）は予定の "step" の種類数（重複を除く）とする
# 判断: 予定が空なら steps は 0、vram_use_ratio は 0.0 とする
# 判断: 予定の要素に必要な鍵（step・action・layer）が無い時、または action が load・evict 以外の時は ValueError にする

REQUIRED_KEYS = ("step", "action", "layer")
ALLOWED_ACTIONS = ("load", "evict")


# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["枠の数・使用番号・層の番号を確かめるために使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、数としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"summarize_offload":"オフロード予定から読み込み数・追い出し数・使用回数・VRAM の使用割合を返す"},
#  "処理":["schedule が配列か、要素が辞書かを確かめる","vram_slots が 1 以上の整数か確かめる","各要素の鍵・action・step・layer を確かめる","load と evict の数を数え、step の種類数を求める","予定が空なら割合を 0.0 にする","読み込み数が vram_slots 未満なら 1.0、それ以外は 読み込み数 ÷（読み込み数 + 追い出し数）を小数第 4 位に丸める"],
#  "引数":{"schedule":"neo_offload_schedule.offload_schedule の戻り値（step・action・layer を持つ辞書の配列）","vram_slots":"VRAM の枠の数（1 以上）"},
#  "戻り値":{"loads":"読み込みの数","evicts":"追い出しの数","steps":"使用回数（step の種類数）","vram_use_ratio":"VRAM の使用割合（小数第 4 位まで）"},
#  "副作用":"なし（引数の配列は変えない）",
#  "エラー":{"TypeError":"schedule が配列でない時、要素が辞書でない時、または数値が整数でない時","ValueError":"vram_slots が 1 未満の時、鍵が無い時、action が load・evict 以外の時"},
#  "補足":["空の予定なら全て 0 と 0.0 を返す"]}
def summarize_offload(schedule: list[dict], vram_slots: int) -> dict:
    # 予定が配列かを確かめる
    if not isinstance(schedule, list):
        raise TypeError("schedule は配列で指定してください")

    # 枠の数を確かめる
    _check_int("vram_slots", vram_slots, 1)

    # 数を数えるための集計
    loads = 0
    evicts = 0
    step_numbers = set()

    # 要素ごとに鍵と値を確かめてから集計する
    for position, item in enumerate(schedule):
        if not isinstance(item, dict):
            raise TypeError("schedule[" + str(position) + "] は辞書で指定してください")
        missing = [key for key in REQUIRED_KEYS if key not in item]
        if missing:
            raise ValueError("schedule[" + str(position) + "] に必須鍵がありません: " + ", ".join(missing))
        _check_int("schedule[" + str(position) + "].step", item["step"], 0)
        _check_int("schedule[" + str(position) + "].layer", item["layer"], 0)
        if item["action"] not in ALLOWED_ACTIONS:
            raise ValueError("schedule[" + str(position) + "] の action は load か evict にしてください")

        # 読み込みと追い出しを数え、使用番号を集める
        if item["action"] == "load":
            loads += 1
        else:
            evicts += 1
        step_numbers.add(item["step"])

    # 使用回数は使用番号の種類数
    steps = len(step_numbers)

    # 使用割合を決める（判断の行の簡易式）
    if steps == 0:
        # 予定が空なら使用が無いので 0.0
        vram_use_ratio = 0.0
    elif loads < vram_slots:
        # 枠の数に届く読み込みが無ければ、枠は埋まらなかったとみなす
        vram_use_ratio = 1.0
    else:
        vram_use_ratio = round(loads / (loads + evicts), 4)

    return {"loads": loads, "evicts": evicts, "steps": steps, "vram_use_ratio": vram_use_ratio}
