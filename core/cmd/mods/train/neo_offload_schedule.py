# Neo の層を VRAM の枠へ読み込み、枠が埋まれば最も長く使われていない層を追い出す順序を決める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 枠の中の層は、最後に使われた使用番号が最も古いものを「最も長く使われていない層」とする
# 判断: 既に枠にある層を使う時は何も出さず、最後の使用番号だけを更新する
# 判断: 枠が埋まっている時は、追い出し（evict）を先に出し、続けて読み込み（load）を出す
# 判断: 層の番号は 0 以上の整数だけを受け付け、負の番号は ValueError にする
# 判断: 同じ使用番号の中で、追い出し・読み込みは 1 件ずつ出す（使用 1 回につき多くても 2 件）

from __future__ import annotations


# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["枠の数と層の番号を確かめるために使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、番号や枠の数としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"offload_schedule":"使用順に従い、VRAM の枠への読み込みと追い出しの列を返す"},
#  "処理":["use_sequence が配列か確かめ、各層の番号が 0 以上の整数か確かめる","vram_slots が 1 以上の整数か確かめる","使用順に 1 つずつ見て、枠にあれば最後の使用番号だけ更新する","枠に無く空きがあれば読み込みを出す","枠が埋まっていれば最も古く使われた層を追い出し、続けて読み込みを出す"],
#  "引数":{"use_sequence":"層の番号を使う順に並べた配列","vram_slots":"VRAM の枠の数（1 以上）"},
#  "戻り値":"要素が {step・action・layer} の辞書の配列。action は load か evict。step は使用の番号（0 始まり）",
#  "副作用":"なし（引数の配列は変えない）",
#  "エラー":{"TypeError":"use_sequence が配列でない時、または中身・vram_slots が整数でない時","ValueError":"vram_slots が 1 未満の時、または層の番号が負の時"},
#  "補足":["空の使用順なら空の配列を返す","既に枠にある層は、読み込みも追い出しも出さない"]}
def offload_schedule(use_sequence: list[int], vram_slots: int) -> list[dict]:
    # 使用順の型と中身を確かめる
    if not isinstance(use_sequence, list):
        raise TypeError("use_sequence は配列で指定してください")
    for position, layer in enumerate(use_sequence):
        _check_int("use_sequence[" + str(position) + "]", layer, 0)

    # 枠の数を確かめる
    _check_int("vram_slots", vram_slots, 1)

    # 枠の中の層と、その層が最後に使われた使用番号
    last_used = {}
    result = []

    for step, layer in enumerate(use_sequence):
        if layer in last_used:
            # 枠に既にある層は、最後の使用番号だけ更新する
            last_used[layer] = step
            continue

        # 枠が埋まっていれば、最も古く使われた層を先に追い出す
        if len(last_used) >= vram_slots:
            oldest = min(last_used, key=lambda held: last_used[held])
            del last_used[oldest]
            result.append({"step": step, "action": "evict", "layer": oldest})

        # 空いた枠へ読み込む
        last_used[layer] = step
        result.append({"step": step, "action": "load", "layer": layer})

    return result
