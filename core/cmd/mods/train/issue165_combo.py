"""Issue #165 の再現可能な組み合わせ探索を行う純粋関数の集まりです。

演算子と学習方法の選択肢を直積で並べ、設定と seed から安定した実行 id を作り、
seed で決まる順番に並べ替え、スコアの上位を選びます。
外部接続・ファイル入出力・学習の実行は行いません。
"""

import itertools
import math
import random


# {"責務":"整数の引数か判定する","処理":["int かどうかを確かめる","bool は整数として扱わない"],"引数":{"value":"判定する値"},"戻り値":"整数なら True","エラー":"なし"}
def _is_int(value):
    # bool は int の部分型なので、先に除く
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":"seed が 0 以上の整数か検査する","処理":["整数で bool でないことを確かめる","0 未満なら誤りにする"],"引数":{"seed":"検査する seed"},"戻り値":"なし","エラー":"seed が不正な時は ValueError"}
def _check_seed(seed):
    if not _is_int(seed) or seed < 0:
        raise ValueError("seed は 0 以上の整数で指定してください")


# {"責務":"設定が文字列キーの辞書か検査する","処理":["辞書かどうかを確かめる","キーがすべて文字列かを確かめる"],"引数":{"config":"検査する設定"},"戻り値":"なし","エラー":"設定が辞書でない・キーが文字列でない時は ValueError"}
def _check_config(config):
    if not isinstance(config, dict):
        raise ValueError("設定は辞書で指定してください")
    for key in config:
        if not isinstance(key, str):
            raise ValueError("設定のキーは文字列で指定してください")


# {"責務":"選択肢の辞書から全組み合わせを名前の昇順の辞書順で作る","処理":["options が空でない辞書かを確かめる","名前がすべて文字列か確かめる","各値が空でないリストかを確かめる","名前を昇順に並べて itertools.product で直積を作る","各組を名前と値の辞書にして返す"],"引数":{"options":"名前から選択肢のリストへの辞書"},"戻り値":"組み合わせの辞書のリスト","エラー":"options が辞書でない・空・値が空リストや非リストの時は ValueError"}
def grid(options):
    # 入力の形を先に検査し、誤りを利用者向けの日本語の ValueError にする
    if not isinstance(options, dict):
        raise ValueError("選択肢は辞書で指定してください")
    if len(options) == 0:
        raise ValueError("選択肢が空です")
    for name in options:
        if not isinstance(name, str):
            raise ValueError("選択肢の名前は文字列で指定してください")
        values = options[name]
        if not isinstance(values, list) or len(values) == 0:
            raise ValueError("選択肢 " + name + " は空でないリストで指定してください")
    # 名前の昇順に並べると、出力の順番が引数の並び方に左右されない
    names = sorted(options)
    combos = itertools.product(*(options[name] for name in names))
    return [dict(zip(names, combo)) for combo in combos]


# {"責務":"設定と seed から安定した実行 id の文字列を作る","処理":["設定と seed を検査する","キーを昇順に並べて key=value を作る","& で連結し末尾に #seed=<seed> を付ける"],"引数":{"config":"選択肢の値の辞書","seed":"0 以上の整数"},"戻り値":"実行 id の文字列","エラー":"設定や seed が不正な時は ValueError"}
def run_id(config, seed):
    _check_config(config)
    _check_seed(seed)
    # キーの順番を固定し、同じ設定から必ず同じ文字列を作る
    pairs = [key + "=" + str(config[key]) for key in sorted(config)]
    return "&".join(pairs) + "#seed=" + str(seed)


# {"責務":"seed で決まる再現可能な順番に設定の並びを並べ替える","処理":["configs がリストかと seed を検査する","リストの複写を作る","random.Random(seed) で複写を並べ替える"],"引数":{"configs":"設定の辞書のリスト","seed":"0 以上の整数"},"戻り値":"並べ替えた新しいリスト（元のリストは変えない）","エラー":"configs がリストでない・seed が不正な時は ValueError"}
def reproducible_order(configs, seed):
    if not isinstance(configs, list):
        raise ValueError("設定の並びはリストで指定してください")
    _check_seed(seed)
    # 元のリストを変えないよう複写してから並べ替える
    copied = list(configs)
    random.Random(seed).shuffle(copied)
    return copied


# {"責務":"スコアの上位 k 件を選ぶ","処理":["results・direction・k を検査する","各結果の config と score を検査し score を実数にする","run_id(config, 0) を同点の順番に使う","max は大きい順、min は小さい順に並べる","先頭 k 件を返す"],"引数":{"results":"config と score を持つ辞書のリスト","k":"1 以上の整数","direction":"max か min"},"戻り値":"上位の結果の辞書のリスト","エラー":"引数が不正な時は ValueError"}
def select_top(results, k, direction):
    if not isinstance(results, list):
        raise ValueError("結果の並びはリストで指定してください")
    if direction not in ("max", "min"):
        raise ValueError("方向は max か min で指定してください")
    if not _is_int(k) or k < 1:
        raise ValueError("k は 1 以上の整数で指定してください")
    scored = []
    for item in results:
        if not isinstance(item, dict) or "config" not in item or "score" not in item:
            raise ValueError("結果は config と score を持つ辞書で指定してください")
        _check_config(item["config"])
        score = _to_finite_float(item["score"])
        # 同点の並びを固定するため、設定から作った実行 id（seed は 0）を使う
        scored.append((score, run_id(item["config"], 0), item))
    if direction == "max":
        scored.sort(key=lambda entry: (-entry[0], entry[1]))
    else:
        scored.sort(key=lambda entry: (entry[0], entry[1]))
    return [entry[2] for entry in scored[:k]]


# {"責務":"スコアを有限の実数に変える","処理":["bool と非数値を除く","float に変換して有限かを確かめる"],"引数":{"score":"検査するスコア"},"戻り値":"有限の float","エラー":"bool・非数値・無限大・NaN の時は ValueError"}
def _to_finite_float(score):
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("スコアは有限の実数で指定してください")
    try:
        value = float(score)
    except OverflowError as error:
        raise ValueError("スコアは有限の実数で指定してください") from error
    if not math.isfinite(value):
        raise ValueError("スコアは有限の実数で指定してください")
    return value
