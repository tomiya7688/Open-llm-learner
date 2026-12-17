# Neo の先読み計画（neo_prefetch_plan の戻り値）が、実際の使用順と合っていたかを確かめる純粋な関数。的中率を小数第 4 位で返す。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 各先読み（at_step）の次の使用は use_sequence[at_step + 1] とし、先読みの値（prefetch）と一致すれば的中とする
# 判断: at_step が 0 未満、または at_step + 1 が使用順の長さ以上になる時は ValueError にする
# 判断: 先読みが空の時は、使用順の内容に関係なく 0.0 を返す（型の検査は先に行う）
# 判断: 先読みの要素に必要な鍵（at_step・prefetch）が無い時は ValueError にする

REQUIRED_KEYS = ("at_step", "prefetch")


# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["使用番号・層の番号を確かめるために使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、番号としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"hit_rate":"先読み計画が実際の使用順と一致した割合（的中率）を返す"},
#  "処理":["prefetch と use_sequence が配列か確かめる","use_sequence の各要素が整数か確かめる","先読みが空なら 0.0 を返す","各先読みの鍵を確かめ、at_step の範囲を確かめる","use_sequence[at_step + 1] と prefetch が一致すれば的中数を増やす","的中数 ÷ 先読みの数を小数第 4 位に丸める"],
#  "引数":{"prefetch":"neo_prefetch_plan.prefetch_plan の戻り値（at_step・prefetch を持つ辞書の配列）","use_sequence":"層の番号を使う順に並べた配列"},
#  "戻り値":"的中率（0.0 から 1.0、小数第 4 位まで）",
#  "副作用":"なし（引数は変えない）",
#  "エラー":{"TypeError":"prefetch・use_sequence が配列でない時、または要素の型が違う時","ValueError":"at_step が範囲外の時、または鍵が無い時"},
#  "補足":["先読みが空の時は 0.0 とする（的中を数える対象が無いため）"]}
def hit_rate(prefetch: list[dict], use_sequence: list[int]) -> float:
    # 2 つの引数の型を確かめる
    if not isinstance(prefetch, list):
        raise TypeError("prefetch は配列で指定してください")
    if not isinstance(use_sequence, list):
        raise TypeError("use_sequence は配列で指定してください")

    # 使用順の各要素が層の番号（0 以上の整数）か確かめる
    for position, layer in enumerate(use_sequence):
        _check_int("use_sequence[" + str(position) + "]", layer, 0)

    # 先読みが空なら的中を数える対象が無いので 0.0
    if not prefetch:
        return 0.0

    # 先読みを 1 件ずつ確かめ、次の使用と比べる
    hits = 0
    for position, item in enumerate(prefetch):
        if not isinstance(item, dict):
            raise TypeError("prefetch[" + str(position) + "] は辞書で指定してください")
        missing = [key for key in REQUIRED_KEYS if key not in item]
        if missing:
            raise ValueError("prefetch[" + str(position) + "] に必須鍵がありません: " + ", ".join(missing))
        _check_int("prefetch[" + str(position) + "].at_step", item["at_step"], 0)
        _check_int("prefetch[" + str(position) + "].prefetch", item["prefetch"], 0)

        # 次の使用の番号が使用順の中にあるか確かめる
        next_index = item["at_step"] + 1
        if next_index >= len(use_sequence):
            raise ValueError("prefetch[" + str(position) + "] の at_step が範囲外です")

        # 次の使用と先読みの層が一致すれば的中
        if use_sequence[next_index] == item["prefetch"]:
            hits += 1

    return round(hits / len(prefetch), 4)
