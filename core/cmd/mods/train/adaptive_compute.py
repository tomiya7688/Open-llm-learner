"""不確実性と予算に応じて推論の計算量を配分する、標準ライブラリのみの純粋関数群です。

Issue #154（P1 研究）の対象です。モデルや学習には依存しません。
設計の詳細は docs/design/issue-154-adaptive-compute.md を参照してください。
"""

import math


# {"責務":"数値が bool でないことと、有限な実数であることを検査する","処理":["bool を拒否する","int と float 以外を拒否する","nan と inf を拒否する"],"引数":{"name":"エラー文に出す引数名","value":"検査する値"},"戻り値":"検査を通った値を float で返す","エラー":"ValueError（日本語）"}
def _as_finite_number(name, value):
    # bool は int の部分類なので先に拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値である必要があります")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{name} は有限な数値である必要があります")
    return number


# {"責務":"数値が [0, 1] の範囲にあることを検査する","処理":["有限な実数か検査する","0 以上 1 以下か検査する"],"引数":{"name":"エラー文に出す引数名","value":"検査する値"},"戻り値":"検査を通った値を float で返す","エラー":"ValueError（日本語）"}
def _as_unit_interval(name, value):
    number = _as_finite_number(name, value)
    if number < 0.0 or number > 1.0:
        raise ValueError(f"{name} は 0 以上 1 以下である必要があります")
    return number


# {"責務":"整数（bool を除く）であることを検査する","処理":["bool を拒否する","int 以外を拒否する"],"引数":{"name":"エラー文に出す引数名","value":"検査する値"},"戻り値":"検査を通った値を int で返す","エラー":"ValueError（日本語）"}
def _as_int(name, value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数である必要があります")
    return value


# {"責務":"確率分布の Shannon エントロピー（単位は nat）を計算する","処理":["空リストを拒否する","各要素が [0, 1] の数値か検査する","総和が 1 から 1e-6 以内か検査する","-Σ p log p を計算し、p が 0 の項は 0 として扱う"],"引数":{"probs":"確率のリスト。各要素は [0, 1]、総和は 1 付近"},"戻り値":"エントロピー（nat、0 以上の float）","エラー":"probs が空、要素が数値でない・範囲外、総和が 1 から外れる時に ValueError（日本語）"}
def entropy(probs):
    if not isinstance(probs, list):
        raise ValueError("probs はリストである必要があります")
    if len(probs) == 0:
        raise ValueError("probs は 1 要素以上である必要があります")
    # 各要素を検査し、総和を同時に求める
    values = [_as_unit_interval("probs の要素", p) for p in probs]
    total = sum(values)
    if abs(total - 1.0) > 1e-6:
        raise ValueError("probs の総和は 1 である必要があります")
    result = 0.0
    for p in values:
        # p が 0 の項は極限値 0 を使う
        if p > 0.0:
            result -= p * math.log(p)
    # 丸めで -0.0 になる場合を 0.0 に正規化する
    return result + 0.0


# {"責務":"不確実性から実行ステップ数を決め、予算で上限を掛ける","処理":["引数の型と範囲を検査する","不確実性を [0, log(num_classes)] の範囲で 0 から 1 に正規化し、上限を超える分は 1 に丸める","正規化値を min_steps から max_steps へ線形に写し、四捨五入で整数にする","予算を上限として適用する"],"引数":{"uncertainty":"不確実性（nat、0 以上の有限な数）","budget":"使ってよいステップ数の上限（1 以上の int）","min_steps":"最小ステップ数（1 以上の int、既定 1）","max_steps":"最大ステップ数（min_steps 以上の int、既定 8）","num_classes":"分類の候補数（2 以上の int、既定 2）。正規化の上限は log(num_classes)"},"戻り値":"実行するステップ数（int、min(1 以上, budget) 以下）","エラー":"引数の型・範囲が不正な時に ValueError（日本語）"}
def choose_steps(uncertainty, budget, min_steps=1, max_steps=8, num_classes=2):
    value = _as_finite_number("uncertainty", uncertainty)
    if value < 0.0:
        raise ValueError("uncertainty は 0 以上である必要があります")
    budget = _as_int("budget", budget)
    if budget < 1:
        raise ValueError("budget は 1 以上である必要があります")
    min_steps = _as_int("min_steps", min_steps)
    if min_steps < 1:
        raise ValueError("min_steps は 1 以上である必要があります")
    max_steps = _as_int("max_steps", max_steps)
    if max_steps < min_steps:
        raise ValueError("max_steps は min_steps 以上である必要があります")
    num_classes = _as_int("num_classes", num_classes)
    if num_classes < 2:
        raise ValueError("num_classes は 2 以上である必要があります")
    # 正規化の上限は一様分布のエントロピー log(num_classes)
    top = math.log(num_classes)
    ratio = min(value / top, 1.0)
    # 線形写像して四捨五入し、予算で頭打ちにする
    steps = min_steps + round(ratio * (max_steps - min_steps))
    return int(min(steps, budget))


# {"責務":"信頼度が閾値に達したかで推論を止めるかを判定する","処理":["confidence と threshold が [0, 1] の数値か検査する","confidence が threshold 以上なら True を返す"],"引数":{"confidence":"現在の信頼度（[0, 1]）","threshold":"停止に必要な信頼度（[0, 1]）"},"戻り値":"confidence >= threshold なら True、それ以外は False","エラー":"範囲外や数値でない時に ValueError（日本語）"}
def should_stop(confidence, threshold):
    conf = _as_unit_interval("confidence", confidence)
    thr = _as_unit_interval("threshold", threshold)
    return conf >= thr


# {"責務":"ステップ関数を繰り返し呼び、信頼度が閾値に達した時点で早期に止める","処理":["max_steps と threshold を検査する","step_index を 0 から順に step_fn へ渡して呼ぶ","返された信頼度を検査し、閾値以上になったら直ちに止める","閾値に達しなければ max_steps まで実行する"],"引数":{"step_fn":"step_fn(x, step_index) を受け取り (output, confidence) を返す関数。confidence は [0, 1]","x":"入力。そのまま step_fn へ渡す","max_steps":"最大実行回数（1 以上の int）","threshold":"停止に必要な信頼度（[0, 1]）"},"戻り値":"dict。output は最後に得た出力、steps_used は実行したステップ数（int）、confidence は最後の信頼度（float）","エラー":"引数が不正、step_fn の戻り値が (output, confidence) の形でない、confidence が範囲外の時に ValueError（日本語）。step_fn が呼べない時は step_fn の例外をそのまま送出する"}
def run_adaptive(step_fn, x, max_steps, threshold):
    max_steps = _as_int("max_steps", max_steps)
    if max_steps < 1:
        raise ValueError("max_steps は 1 以上である必要があります")
    thr = _as_unit_interval("threshold", threshold)
    if not callable(step_fn):
        raise ValueError("step_fn は呼び出し可能である必要があります")
    output = None
    confidence = 0.0
    steps_used = 0
    for index in range(max_steps):
        result = step_fn(x, index)
        # 戻り値は長さ 2 のタプルまたはリストである必要がある
        if not isinstance(result, (tuple, list)) or len(result) != 2:
            raise ValueError("step_fn は (output, confidence) を返す必要があります")
        output, raw_conf = result
        confidence = _as_unit_interval("step_fn の confidence", raw_conf)
        steps_used = index + 1
        if should_stop(confidence, thr):
            break
    return {"output": output, "steps_used": steps_used, "confidence": float(confidence)}


# {"責務":"打ち切ったステップ数から、節約できた計算量の割合を求める","処理":["steps_used と max_steps が int か検査する","1 <= steps_used <= max_steps か検査する","1 - steps_used / max_steps を計算する"],"引数":{"steps_used":"実際に実行したステップ数（1 以上 max_steps 以下の int）","max_steps":"最大ステップ数（1 以上の int）"},"戻り値":"節約率（[0, 1) の float。全ステップ実行なら 0.0）","エラー":"型や範囲が不正な時に ValueError（日本語）"}
def compute_saved(steps_used, max_steps):
    steps_used = _as_int("steps_used", steps_used)
    max_steps = _as_int("max_steps", max_steps)
    if max_steps < 1:
        raise ValueError("max_steps は 1 以上である必要があります")
    if steps_used < 1:
        raise ValueError("steps_used は 1 以上である必要があります")
    if steps_used > max_steps:
        raise ValueError("steps_used は max_steps 以下である必要があります")
    return 1.0 - steps_used / max_steps
