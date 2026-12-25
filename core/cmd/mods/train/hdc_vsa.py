"""超次元計算（HDC/VSA）の最小実装。

標準ライブラリのみを使い、bipolar ベクトル（+1/-1 のリスト）に対する
束縛（bind）・束ね（bundle）・置換（permute）・類似度・記憶からの検索（cleanup）
と、役割と充填子の対からなるレコードの符号化を提供する。
乱数は random.Random(seed) に限定し、同じシードから同じ結果を得られるようにする。
"""

import random


# {"責務":"整数引数が bool でない int であることを検証する","処理":["bool と int 以外を ValueError にする"],"引数":{"value":"検証する値","name":"エラー文に出す引数名"},"戻り値":"なし（検証のみ）","エラー":"value が int でない、または bool の時 ValueError"}
def _check_int(value, name):
    # bool は int の部分型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください。")


# {"責務":"bipolar ベクトルの要素が +1 か -1 の int であることを検証し、リストに変換する","処理":["list か tuple であることを確認する","各要素が bool でない int で、値が +1 か -1 であることを確認する"],"引数":{"vector":"検証する bipolar ベクトル","name":"エラー文に出す引数名"},"戻り値":"検証済みの新しい list","エラー":"list/tuple でない、または要素が +1/-1 の int でない時 ValueError"}
def _check_bipolar(vector, name):
    if not isinstance(vector, (list, tuple)):
        raise ValueError(f"{name} はリストで指定してください。")
    for item in vector:
        if isinstance(item, bool) or not isinstance(item, int) or item not in (1, -1):
            raise ValueError(f"{name} の要素は +1 か -1 の整数にしてください。")
    return list(vector)


# {"責務":"2つのベクトルの長さが同じであることを検証する","処理":["長さが異なれば ValueError にする"],"引数":{"a":"1つ目のベクトル","b":"2つ目のベクトル"},"戻り値":"なし（検証のみ）","エラー":"長さが異なる時 ValueError"}
def _check_same_length(a, b):
    if len(a) != len(b):
        raise ValueError(f"ベクトルの長さが一致しません（{len(a)} と {len(b)}）。")


# {"責務":"指定次元の bipolar ベクトルを、シードから決定的に生成する","処理":["dim が 1 以上の int（bool 不可）であることを検証する","seed が int（bool 不可）であることを検証する","random.Random(seed) で各要素を +1 / -1 から選ぶ"],"引数":{"dim":"ベクトルの次元（1 以上の整数）","seed":"乱数シード（整数）"},"戻り値":"長さ dim の +1/-1 の list[int]","エラー":"dim が 1 未満や整数でない、または seed が整数でない時 ValueError"}
def random_hv(dim, seed):
    _check_int(dim, "dim")
    if dim < 1:
        raise ValueError("dim は 1 以上の整数にしてください。")
    _check_int(seed, "seed")
    rng = random.Random(seed)
    return [rng.choice((1, -1)) for _ in range(dim)]


# {"責務":"2つの bipolar ベクトルを要素ごとの積で束縛する","処理":["長さが一致することを確認する","同じ位置の要素同士を掛け合わせる"],"引数":{"a":"1つ目のベクトル","b":"2つ目のベクトル"},"戻り値":"要素ごとの積の list[int]","エラー":"長さが一致しない、または要素が +1/-1 でない時 ValueError"}
def bind(a, b):
    a = _check_bipolar(a, "a")
    b = _check_bipolar(b, "b")
    _check_same_length(a, b)
    # 束縛は要素ごとの積なので、同じ束縛をもう一度かけると元に戻る
    return [x * y for x, y in zip(a, b)]


# {"責務":"複数の bipolar ベクトルを要素ごとの符号和で束ねる","処理":["リストが空でないことを確認する","各ベクトルを検証し、長さが全て等しいことを確認する","位置ごとに和を取り、正なら +1、負なら -1 とする","和が 0 の時は +1 とする"],"引数":{"vectors":"束ねる bipolar ベクトルのリスト（空不可、長さは全て等しい）"},"戻り値":"符号和の list[int]","エラー":"リストが空、長さが不一致、または要素が +1/-1 でない時 ValueError"}
def bundle(vectors):
    if not isinstance(vectors, (list, tuple)) or len(vectors) == 0:
        raise ValueError("vectors は空でないリストで指定してください。")
    checked = [_check_bipolar(v, "vectors の要素") for v in vectors]
    length = len(checked[0])
    for v in checked[1:]:
        _check_same_length(checked[0], v)
    sums = [0] * length
    for v in checked:
        for i, x in enumerate(v):
            sums[i] += x
    # 同数で打ち消し合う（和が 0）位置は +1 に寄せ、結果を決定的にする
    return [1 if s >= 0 else -1 for s in sums]


# {"責務":"2つのベクトルの正規化内積（類似度）を求める","処理":["長さが一致することを確認する","内積を長さで割って [-1, 1] の値にする"],"引数":{"a":"1つ目のベクトル","b":"2つ目のベクトル"},"戻り値":"類似度の float（-1.0 から 1.0）","エラー":"長さが不一致、空、または要素が数値でない時 ValueError"}
def similarity(a, b):
    if len(a) == 0:
        raise ValueError("空のベクトルの類似度は計算できません。")
    _check_same_length(a, b)
    dot = sum(x * y for x, y in zip(a, b))
    return dot / len(a)


# {"責務":"ベクトルを右へ k 要素、巡回シフトする（順序の符号化に使う）","処理":["k が整数（bool 不可）であることを検証する","各位置 i の値を v[(i - k) mod n] とする"],"引数":{"v":"シフトするベクトル","k":"右へシフトする量（負の値も可）"},"戻り値":"シフト後の新しい list","エラー":"k が整数でない時 ValueError"}
def permute(v, k):
    _check_int(k, "k")
    n = len(v)
    if n == 0:
        return []
    return [v[(i - k) % n] for i in range(n)]


# {"責務":"系列を、位置ごとに置換してから束ねた1つのベクトルに符号化する","処理":["系列が空でないことを確認する","各要素を位置 0..n-1 の番号で permute する","permute 後のベクトルを bundle する"],"引数":{"vectors":"符号化する bipolar ベクトルの系列（空不可）"},"戻り値":"系列を表す list[int]","エラー":"系列が空、または要素の検証に失敗した時 ValueError"}
def encode_sequence(vectors):
    if not isinstance(vectors, (list, tuple)) or len(vectors) == 0:
        raise ValueError("系列は空でないリストで指定してください。")
    shifted = [permute(v, i) for i, v in enumerate(vectors)]
    return bundle(shifted)


# {"責務":"問い合わせベクトルに最も近い記憶の名前と類似度を返す","処理":["記憶が空でないことを確認する","各記憶との類似度を求める","最大の類似度を持つ名前を返す（同点は先に登録された名前）"],"引数":{"query":"問い合わせの bipolar ベクトル","memory":"名前から bipolar ベクトルへの dict"},"戻り値":"(名前, 類似度) のタプル","エラー":"memory が空、dict でない、または長さが不一致の時 ValueError"}
def cleanup(query, memory):
    if not isinstance(memory, dict) or len(memory) == 0:
        raise ValueError("memory は空でない dict で指定してください。")
    best_name = None
    best_score = None
    for name, vec in memory.items():
        score = similarity(query, vec)
        # 厳密な大小比較にし、同点は先に登録された名前を残す
        if best_score is None or score > best_score:
            best_name = name
            best_score = score
    return best_name, best_score


# {"責務":"役割と充填子の対からなる記録を、束縛して束ねた1つのベクトルにする","処理":["対が空でないことを確認する","名前を初出順に番号付けし、番号 i のシードは seed + i とする","役割と充填子の各ベクトルを random_hv で作る","対ごとに bind し、全体を bundle する"],"引数":{"pairs":"(役割名, 充填子名) の対のリスト（空不可、名前は str）","dim":"ベクトルの次元（1 以上）","seed":"基準となる乱数シード"},"戻り値":"記録を表す list[int]","エラー":"対が空、対の形式が不正、名前が str でない、または dim/seed が不正な時 ValueError"}
def make_record(pairs, dim, seed):
    if not isinstance(pairs, (list, tuple)) or len(pairs) == 0:
        raise ValueError("pairs は空でないリストで指定してください。")
    # 役割と充填子の名前を初出順に番号付けする（同じ名前は同じベクトルになる）
    index = {}
    for pair in pairs:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("pairs の要素は (役割名, 充填子名) の2要素にしてください。")
        for name in pair:
            if not isinstance(name, str):
                raise ValueError("役割名と充填子名は文字列で指定してください。")
            if name not in index:
                index[name] = len(index)
    vectors = {name: random_hv(dim, seed + idx) for name, idx in index.items()}
    bound = [bind(vectors[role], vectors[filler]) for role, filler in pairs]
    return bundle(bound)
