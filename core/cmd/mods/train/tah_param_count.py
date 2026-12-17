# TAH の設定からパラメータ数を整数で見積る純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: M 層・W 層・G 層は同じ見積り（投影 4d² と FFN 8d²、合計 12d²、d は頭の数 × 頭の次元）とする
# 判断: per_layer_type は 1 層の値ではなく、その種類の層を全部足した値とする（合計は embedding と合わせる）
# 判断: vocab が無い・不正な時は ValueError にする（埋め込みの大きさが決まらないため）

from tah_config import validate_config
from tah_layer_pattern import parse_pattern


# {"責務":{"estimate_params":"TAH の設定から、埋め込みと各層のパラメータ数を見積る"},
#  "処理":["辞書か確かめる","validate_config で設定を検査し、問題があれば ValueError にする","vocab が 1 以上の整数か確かめる","d = 頭の数 × 頭の次元を求める","層ごとに 12 × d² を種類別に足し、埋め込み vocab × d を加えて合計にする"],
#  "引数":{"config":"設定辞書（tah_config の必須キーに加えて vocab（1 以上の整数））"},
#  "戻り値":{"total":"埋め込みと全層の合計（整数）","per_layer_type":{"M":"M 層の合計","W":"W 層の合計","G":"G 層の合計"},"embedding":"埋め込みの見積り（vocab × d）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"config が辞書でない時、vocab が整数でない時（bool を含む）","ValueError":"設定に問題がある時、vocab が 1 未満の時"},
#  "補足":["投影は 4 × d²、FFN は d × 4 × d × 2 = 8 × d²（合計 12 × d²）","整数だけで計算するので結果も整数になる"]}
def estimate_params(config):
    if not isinstance(config, dict):
        raise TypeError("設定は辞書で指定してください")

    result = validate_config(config)
    if not result["ok"]:
        raise ValueError("設定に問題があります: " + "、".join(result["problems"]))

    # vocab は必須（無ければ埋め込みの大きさが決まらないため ValueError）
    if "vocab" not in config:
        raise ValueError("vocab が指定されていません")
    vocab = config["vocab"]
    if isinstance(vocab, bool) or not isinstance(vocab, int):
        raise TypeError("vocab は整数で指定してください")
    if vocab < 1:
        raise ValueError("vocab は 1 以上で指定してください")

    # d は頭の数 × 頭の次元（投影の一辺）
    d = config["heads"] * config["head_dim"]

    # 1 層あたり: 投影 4d² と FFN 8d² の合計 12d²
    per_layer = 12 * d * d
    layers = parse_pattern(config["pattern"])["layers"]
    per_layer_type = {"M": 0, "W": 0, "G": 0}
    for kind in layers:
        per_layer_type[kind] += per_layer

    # 埋め込みは語彙数 × d
    embedding = vocab * d
    total = embedding + sum(per_layer_type.values())

    return {"total": total, "per_layer_type": per_layer_type, "embedding": embedding}
