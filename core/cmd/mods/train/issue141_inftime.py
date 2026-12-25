"""Issue #141（推論時の適応・動的メモリ・重み生成）の純粋関数。

標準ライブラリ（math）のみを使い、外部状態や副作用を持たない。
実際のモデルの推論時重み更新や学習への接続は対象外である。
"""

import math


# {"責務":"有限な数値かどうかを判定する","処理":["bool を数値から除外する","int と float のみ受け付ける","math.isfinite で有限性を確認する"],"引数":{"v":"判定する値"},"戻り値":"有限な int または float なら True、それ以外は False","エラー":"なし（判定のみを行い例外を送出しない）"}
def _is_finite_number(v):
    # bool は int の派生型だが、数値入力としては扱わない
    if isinstance(v, bool):
        return False
    if not isinstance(v, (int, float)):
        return False
    return math.isfinite(float(v))


# {"責務":"指数移動平均（EMA）の状態を1ステップ更新する","処理":["rate が (0,1] の有限数かを検査する","state と x が有限数かを検査する","state + rate * (x - state) を計算して返す"],"引数":{"state":"現在の状態値（有限の実数）","x":"今回の観測値（有限の実数）","rate":"更新率（0より大きく1以下）"},"戻り値":"更新後の状態値（float）","エラー":"state・x・rate のいずれかが条件を満たさない場合に ValueError"}
def ema_update(state, x, rate):
    # 入力の検証を先に行い、不正値を計算に流さない
    if not _is_finite_number(state):
        raise ValueError("state は有限の数値である必要があります")
    if not _is_finite_number(x):
        raise ValueError("x は有限の数値である必要があります")
    if not _is_finite_number(rate) or not (0 < float(rate) <= 1):
        raise ValueError("rate は (0, 1] の有限の数値である必要があります")
    return float(state) + float(rate) * (float(x) - float(state))


# {"責務":"辞書メモリに値を書き込んだ新しい辞書を返す（元の辞書は変更しない）","処理":["memory が dict かと capacity が 1 以上の int かを検査する","既存キーなら削除して末尾（最新）へ移す","挿入順で先頭（最古）のキーを容量を超える分だけ削除する"],"引数":{"memory":"元の辞書（変更されない）","key":"書き込むキー","value":"書き込む値","capacity":"保持する最大件数（1 以上の int）"},"戻り値":"書き込み後の新しい dict","エラー":"memory が dict でない場合は TypeError、capacity が不正な場合は ValueError"}
def write_memory(memory, key, value, capacity):
    if not isinstance(memory, dict):
        raise TypeError("memory は dict である必要があります")
    if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
        raise ValueError("capacity は 1 以上の int である必要があります")
    # 元の辞書を壊さないよう、コピーに対して操作する
    new_memory = dict(memory)
    if key in new_memory:
        # 再書き込みは削除してから末尾に入れ直し、最新位置へ移す
        del new_memory[key]
    new_memory[key] = value
    while len(new_memory) > capacity:
        oldest_key = next(iter(new_memory))
        del new_memory[oldest_key]
    return new_memory


# {"責務":"辞書メモリから値を読み出す","処理":["memory が dict かを検査する","key があればその値を返す","key がなければ default を返す"],"引数":{"memory":"読み出す辞書","key":"読み出すキー","default":"キーが無い時に返す値（既定は None）"},"戻り値":"対応する値、またはキーが無い場合の default","エラー":"memory が dict でない場合は TypeError"}
def read_memory(memory, key, default=None):
    if not isinstance(memory, dict):
        raise TypeError("memory は dict である必要があります")
    return memory.get(key, default)


# {"責務":"種ベクトルから決定的な重みベクトルを生成する","処理":["seed_vec が非空の有限数のリストかを検査する","scale が有限数かを検査する","各成分を scale * sin(seed_vec[i] * (i+1)) で計算する"],"引数":{"seed_vec":"種となる非空の有限数リスト","scale":"スケール係数（有限の実数）"},"戻り値":"長さが seed_vec と同じ float のリスト","エラー":"seed_vec・scale が条件を満たさない場合に ValueError"}
def generate_weights(seed_vec, scale):
    if not isinstance(seed_vec, list) or len(seed_vec) == 0:
        raise ValueError("seed_vec は非空のリストである必要があります")
    for v in seed_vec:
        if not _is_finite_number(v):
            raise ValueError("seed_vec の要素は有限の数値である必要があります")
    if not _is_finite_number(scale):
        raise ValueError("scale は有限の数値である必要があります")
    # 同じ入力には常に同じ出力を返す（乱数を使わない）
    return [float(scale) * math.sin(float(seed_vec[i]) * (i + 1)) for i in range(len(seed_vec))]


# {"責務":"損失履歴から適応ステップ数を決める","処理":["max_steps が 1 以上の int かを検査する","損失履歴が有限数のリストかを検査する","履歴が2件未満なら 1 を返す","直近2件の差が 1e-4 未満なら収束とみなし、実行済みステップ数（上限 max_steps）を返す","収束しなければ max_steps を返す"],"引数":{"loss_history":"各ステップの損失の履歴（長さ0以上の有限数リスト）","max_steps":"適応ステップの上限（1 以上の int）"},"戻り値":"適応ステップ数（int）","エラー":"max_steps・loss_history が条件を満たさない場合に ValueError"}
def adapt_steps(loss_history, max_steps):
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps < 1:
        raise ValueError("max_steps は 1 以上の int である必要があります")
    if not isinstance(loss_history, list):
        raise ValueError("loss_history はリストである必要があります")
    for loss in loss_history:
        if not _is_finite_number(loss):
            raise ValueError("loss_history の要素は有限の数値である必要があります")
    if len(loss_history) < 2:
        # 比較できる損失が無いため、最小の1ステップとする
        return 1
    last = float(loss_history[-1])
    prev = float(loss_history[-2])
    if abs(last - prev) < 1e-4:
        # 収束時は実行済みステップ数を返す（1 以上 max_steps 以下）
        return max(1, min(len(loss_history) - 1, max_steps))
    return max_steps
