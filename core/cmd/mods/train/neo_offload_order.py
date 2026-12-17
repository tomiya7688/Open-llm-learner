# Neo のオフロードで、層を追い出す（退避させる）順番を決める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 追い出す候補は「次に使う時刻が遅い層」を先にする。使う予定が無い層（None）は最も安全なので先頭に置く
# 判断: 同じ時刻の層は、層の添字（番号）の小さい順に並べる
# 判断: 層の添字は 0 以上の整数とし、負の添字は ValueError にする
# 判断: 次に使う時刻は 0 以上の整数か None とし、負の時刻は ValueError にする
# 判断: bool は整数として扱わず、TypeError にする

from __future__ import annotations


# {"責務":{"_check_index_value":"辞書の 1 組（層の添字と次に使う時刻）の型と範囲を確かめる"},
#  "処理":["層の添字が bool を含まない int か確かめ、負なら ValueError にする","次に使う時刻が None なら何もしない","次に使う時刻が bool を含まない int か確かめ、負なら ValueError にする"],
#  "引数":{"layer":"層の添字","next_use":"次に使う時刻（None は使う予定が無いことを表す）"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"層の添字、または時刻が int・None 以外の時（bool を含む）","ValueError":"層の添字または時刻が負の時"},
#  "補足":["eviction_order の入力確認だけに使う"]}
def _check_index_value(layer, next_use) -> None:
    # 層の添字は bool を除いた整数である必要がある
    if isinstance(layer, bool) or not isinstance(layer, int):
        raise TypeError("層の添字は整数で指定してください")
    if layer < 0:
        raise ValueError("層の添字は 0 以上で指定してください: " + str(layer))

    # 使う予定が無い時は None で、確かめる値は無い
    if next_use is None:
        return
    if isinstance(next_use, bool) or not isinstance(next_use, int):
        raise TypeError("次に使う時刻は整数か None で指定してください")
    if next_use < 0:
        raise ValueError("次に使う時刻は 0 以上で指定してください: " + str(next_use))


# {"責務":{"eviction_order":"層を追い出す順番を、使う予定が無いものを先頭にして、次に使う時刻が遅い順に並べる"},
#  "処理":["next_use_steps が辞書か確かめる","各組の層の添字と時刻の型と範囲を確かめる","使う予定が無い層（None）を添字の小さい順に集める","使う予定がある層を、時刻の遅い順、同じ時刻なら添字の小さい順に並べる","使う予定が無い層を先頭にして、2 つを連結する"],
#  "引数":{"next_use_steps":"層の添字をキー、次に使う時刻（整数、使う予定が無いなら None）を値にした辞書"},
#  "戻り値":"層の添字の配列（追い出す順）",
#  "副作用":"なし（引数の辞書は変えない）",
#  "エラー":{"TypeError":"辞書でない時、または添字や時刻の型が不正な時","ValueError":"添字または時刻が負の時"},
#  "補足":["空の辞書は空の配列を返す","すべて None の時は添字の小さい順になる"]}
def eviction_order(next_use_steps: dict) -> list:
    if not isinstance(next_use_steps, dict):
        raise TypeError("next_use_steps は辞書で指定してください")

    # 変更の前に全ての組を確かめる
    for layer, next_use in next_use_steps.items():
        _check_index_value(layer, next_use)

    # 使う予定が無い層は先頭に、添字の小さい順で置く
    never_used = sorted(layer for layer, next_use in next_use_steps.items() if next_use is None)

    # 使う予定がある層は、時刻の遅い順（負の時刻で昇順にする）、同じ時刻なら添字の小さい順
    used = sorted(
        ((layer, next_use) for layer, next_use in next_use_steps.items() if next_use is not None),
        key=lambda pair: (-pair[1], pair[0]),
    )

    return never_used + [layer for layer, _ in used]
