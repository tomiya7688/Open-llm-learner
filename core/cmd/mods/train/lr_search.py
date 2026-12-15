# 学習率の候補を比べて最良を選ぶ（U3719）。評価関数は呼び出し側から受け取り、この関数はネットワークや学習を行わない。
# {"責務":{"module":"学習率の候補（正の実数の一覧）を検査し、評価関数で各候補の点数を求め、点数が最も小さい（良い）候補を選ぶ"},
#  "処理":["pick_lr: 候補と評価関数の入力を検査し、各候補を評価して最良を決める"],
#  "引数":[],"戻り値":[],"副作用":{"なし":"評価関数以外の外部への書き込み・通信はしない"},
#  "補足":"点数は小さいほど良い。同点の時は学習率の小さい方を選ぶ"}

MAX_CANDIDATES = 8  # 候補の上限（試行の時間を抑えるため）


# {"責務":{"pick_lr":"学習率の候補を評価し、点数が最も小さい学習率を選ぶ"},
#  "処理":["候補が一覧で、空でなく 8 件以下であることを確かめる","各候補が正の有限な実数で、重複が無いことを確かめる","evaluate が呼び出せることを確かめる","各候補を evaluate で評価し、点数が有限な実数であることを確かめる","点数の小さい順、同点なら学習率の小さい順で最良を選ぶ"],
#  "引数":{"candidates":"学習率の候補の一覧（正の実数。最大 8 件）","evaluate":"学習率（float）を受け取り、点数（float・小さいほど良い）を返す呼び出し可能な値"},
#  "戻り値":{"result":"best_lr（最良の学習率）と scores（str(学習率) をキーにした点数の辞書）を持つ dict"},
#  "副作用":{"なし":"candidates と evaluate の引数を書き換えない"},
#  "エラー":{"ValueError":"候補が空・一覧でない・9 件以上・正でない・有限でない・重複がある時、evaluate が呼べない時、点数が有限な実数でない時"},
#  "補足":"bool は実数として扱わない。整数の候補は float に直して評価する"}
def pick_lr(candidates, evaluate):
    # 候補の型と件数を最初に検査する。
    if not isinstance(candidates, (list, tuple)):
        raise ValueError("candidates は一覧（list）で渡してください")
    if len(candidates) == 0:
        raise ValueError("candidates は 1 件以上必要です")
    if len(candidates) > MAX_CANDIDATES:
        raise ValueError("candidates は 8 件以下にしてください")
    if not callable(evaluate):
        raise ValueError("evaluate は呼び出し可能な値で渡してください")

    # 各候補を正の有限な float に直し、重複を見つける。
    lrs = []
    for value in candidates:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("候補は実数で指定してください")
        lr = float(value)
        if not (lr > 0.0) or lr == float("inf"):
            raise ValueError("候補は正の有限な実数にしてください")
        if lr in lrs:
            raise ValueError("候補に重複があります")
        lrs.append(lr)

    # 候補ごとに評価し、点数が有限な実数であることを確かめる。
    scores = {}
    for lr in lrs:
        score = evaluate(lr)
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValueError("評価の点数は実数で返してください")
        score = float(score)
        if score != score or score in (float("inf"), float("-inf")):
            raise ValueError("評価の点数は有限な実数にしてください")
        scores[str(lr)] = score

    # 点数の小さい順、同点なら学習率の小さい順で並べて先頭を選ぶ。
    best = min(lrs, key=lambda lr: (scores[str(lr)], lr))
    return {"best_lr": best, "scores": scores}
