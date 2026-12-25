"""Issue #140 の文字分割を補助操作として呼び出すための入口。

OPS の名前から関数を選び、params の辞書を受け取って結果の辞書を返します。
"""

from issue140_segment import char_class, class_boundaries, hierarchical_split, split_by_boundaries

# {"責務":"params から text と任意の threshold を読み、文字列を分割する","処理":["params が辞書か確認する","text の存在と型を確認する","threshold が無ければ階層分割、あれば境界スコアによる分割を行う"],"引数":{"params":"text（必須）と threshold（任意、0-1 の数値）を持つ辞書"},"戻り値":"pieces を持つ辞書。threshold が無い時は塊の配列のリスト、ある時は文字列のリスト","エラー":"params が辞書でない時は TypeError、text が無い・不正な時は ValueError"}
def run_segment(params):
    # params が辞書であることを確認する。
    if not isinstance(params, dict):
        raise TypeError("params は辞書である必要があります")
    # 必須の text を確認する。
    if "text" not in params:
        raise ValueError("params に text がありません")
    text = params["text"]
    if not isinstance(text, str):
        raise ValueError("text は文字列である必要があります")

    # threshold が無い時は階層分割の結果を返す。
    if "threshold" not in params:
        return {"pieces": hierarchical_split(text)}

    # threshold がある時は、文字クラスの境界スコアで区切る。
    threshold = params["threshold"]
    return {"pieces": split_by_boundaries(text, class_boundaries(text), threshold)}


# {"責務":"params の char から 1 文字の文字クラスを返す","処理":["params が辞書か確認する","char の存在を確認する","文字クラスを判定する"],"引数":{"params":"char（必須）を持つ辞書"},"戻り値":"class を持つ辞書","エラー":"params が辞書でない時は TypeError、char が無い・不正な時は ValueError"}
def run_char_class(params):
    # params が辞書であることを確認する。
    if not isinstance(params, dict):
        raise TypeError("params は辞書である必要があります")
    # 必須の char を確認する。
    if "char" not in params:
        raise ValueError("params に char がありません")
    return {"class": char_class(params["char"])}


# 操作名から実行関数への対応表。
OPS = {"utility_segment": run_segment, "utility_char_class": run_char_class}
