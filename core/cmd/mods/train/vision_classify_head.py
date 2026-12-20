# 画像の分類ヘッドの選択と検査を行う純粋な関数（docs/design/vision-task-heads.md の 3 に対応）。
# 外部への通信・ファイルの読み書き・学習の実行は行わない。ヘッドの設定と検査結果を辞書で返すだけ。
# {"責務":{"module":"分類ヘッドの種類ごとの設定を返し、クラス数と次元を検査する"},
#  "処理":["_HEAD_SETTINGS: 4 種類のヘッドの損失関数と出力の方式を持つ","vision_classify_head_config: ヘッド名を確かめ、件数の条件を検査して設定を返す"],
#  "補足":"softmax・sigmoid・margin はクラス数 2 以上、knn は保存する例の数 1 以上を要求する。"}

# 既知のヘッドと、その設定（損失関数・出力の方式・件数の要求）
# {"フィールド":{"loss":"学習に使う損失関数の名前（knn は学習を要さないので None）","output":"出力の方式","requires":"検査の種類（classes か examples）"}}
_HEAD_SETTINGS = {
    "softmax": {"loss": "cross_entropy", "output": "softmax", "requires": "classes"},
    "sigmoid": {"loss": "binary_cross_entropy", "output": "sigmoid", "requires": "classes"},
    "margin": {"loss": "arcface_margin", "output": "cosine", "requires": "classes"},
    "knn": {"loss": None, "output": "nearest_neighbor", "requires": "examples"},
}


# {"責務":{"vision_classify_head_config":"分類ヘッドの名前から設定を求め、クラス数・次元・例の数を検査する"},
#  "処理":["head が既知のヘッドか確かめる","次元が 1 以上の整数か確かめる","softmax・sigmoid・margin はクラス数が 2 以上か確かめる","knn は保存する例の数が 1 以上か確かめる","設定と検査結果を辞書にして返す"],
#  "引数":{"head":"ヘッドの名前（softmax・sigmoid・margin・knn のいずれか）","num_classes":"クラス数（整数）","dim":"特徴の次元（1 以上の整数）","num_examples":"knn が保存する例の数（knn の時だけ使う、既定 0）"},
#  "戻り値":{"head":"ヘッドの名前","loss":"損失関数の名前（knn は None）","output":"出力の方式","num_classes":"クラス数","dim":"特徴の次元","num_examples":"保存する例の数","checks":"検査に通った項目の一覧"},
#  "エラー":"未知のヘッド、整数でない値、次元が 1 未満、クラス数が要求より少ない、knn の例の数が 1 未満の時は ValueError",
#  "補足":"bool は整数として扱わない（True を 1 として通さない）。"}
def vision_classify_head_config(head, num_classes, dim, num_examples=0):
    # 未知のヘッドは推測せずに拒否する
    if not isinstance(head, str) or head not in _HEAD_SETTINGS:
        raise ValueError("未知の分類ヘッドです: softmax・sigmoid・margin・knn のいずれかを指定してください")
    settings = _HEAD_SETTINGS[head]

    # 整数でない値（bool を含む）は拒否する
    for name, value in (("num_classes", num_classes), ("dim", dim), ("num_examples", num_examples)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{name} は整数で指定してください")

    # 特徴の次元は 1 以上でなければならない
    if dim < 1:
        raise ValueError("dim は 1 以上にしてください")

    checks = ["dim>=1"]
    if settings["requires"] == "classes":
        # 分類は 2 種類以上が要る（1 種類では区別できない）
        if num_classes < 2:
            raise ValueError(f"{head} はクラス数を 2 以上にしてください")
        checks.append("num_classes>=2")
    else:
        # knn は保存する例が 1 つ以上ないと近傍を探せない
        if num_examples < 1:
            raise ValueError("knn は保存する例の数を 1 以上にしてください")
        checks.append("num_examples>=1")

    return {
        "head": head,
        "loss": settings["loss"],
        "output": settings["output"],
        "num_classes": num_classes,
        "dim": dim,
        "num_examples": num_examples,
        "checks": checks,
    }
