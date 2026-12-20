# 継続学習の経験再生のための、貯水池抽出（Algorithm R）を行う純粋な関数を置く。
# 外部への通信・ファイルへの保存・画面への表示は行わない（同じ seed と入力なら同じ結果になるよう、乱数は random.Random(seed) だけを使う）。
# {"責務":{"module":"経験の一覧から容量内の部分集合を再現可能に無作為抽出する"},
#  "処理":["reservoir_sample: 容量と seed と入力を検証し、Algorithm R で部分集合を作る"],
#  "補足":"戻り値は元の順序を保たない保証はないが、入力の list は変更しない。"}
import random


# {"責務":{"reservoir_sample":"経験の一覧から容量以内の要素を Algorithm R で無作為に抽出する"},
#  "処理":["引数の型と値を検証し、不正なら ValueError を出す","先頭 min(len(items), capacity) 件を貯水池にコピーする","残りの要素を i 件目として、0..i の乱数 j が capacity 未満なら貯水池の j 番目を置き換える"],
#  "引数":{"items":"抽出元の list（変更しない）","capacity":"貯水池の容量（1 以上の int。bool は不可）","seed":"乱数の種（int）"},
#  "戻り値":{"list":"長さ min(len(items), capacity) の新しいリスト"},
#  "副作用":"なし。入力の list は変更しない。乱数は random.Random(seed) の専用インスタンスだけを使う。",
#  "エラー":"items が list でない、capacity が int でない・bool・0 以下、seed が int でない時は ValueError",
#  "補足":"同じ seed と同じ入力なら必ず同じ結果になる。"}
def reservoir_sample(items: list, capacity: int, seed: int) -> list:
    # 入力の型と値を先に検証し、不正な値は推測せずに拒否する
    if not isinstance(items, list):
        raise ValueError("items は list で指定してください")
    if isinstance(capacity, bool) or not isinstance(capacity, int):
        raise ValueError("capacity は int で指定してください")
    if capacity <= 0:
        raise ValueError("capacity は 1 以上で指定してください")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed は int で指定してください")

    # 専用の乱数生成器を使い、グローバルな乱数の状態に影響されないようにする
    rng = random.Random(seed)
    # 先頭から容量分を貯水池に入れる（入力の list は変更せず、コピーを使う）
    reservoir = list(items[:capacity])
    # 容量を超えた分は、確率 capacity/(i+1) で貯水池の既存要素と置き換える
    for i in range(capacity, len(items)):
        j = rng.randint(0, i)
        if j < capacity:
            reservoir[j] = items[i]
    return reservoir
