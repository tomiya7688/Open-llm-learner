# 判断: values が list でない、要素が int/float でない（bool 含む）、window が int でない（bool 含む）時は TypeError。window が 1 未満、または要素が nan・inf の時は ValueError。空リストは window の大小によらず [] を返す。window が要素数より大きい時は ValueError。
import math


# {"責務": "数値リストの移動平均を、窓が揃う位置ごとに求める", "処理": "入力を検査し、先頭から 1 つずつずらした窓の平均を list[float] にする", "引数": {"values": "数値（int または float）の list。bool は不可", "window": "窓幅。1 以上の int（bool は不可）"}, "戻り値": "窓が揃う位置ごとの移動平均の list[float]。窓の数は len(values) - window + 1", "エラー": {"TypeError": "values が list でない、要素が数値でない、または window が int でない", "ValueError": "window が 1 未満、要素が nan・inf、または window が要素数より大きい（空リストを除く）"}}
def moving_average_list(values: list, window: int) -> list[float]:
    # 型を先に確認する。list 以外（tuple など）は受け付けない
    if not isinstance(values, list):
        raise TypeError("values は list で指定してください")
    if isinstance(window, bool) or not isinstance(window, int):
        raise TypeError("window は int で指定してください")
    # 要素は 1 つずつ確認する。bool は数値として扱わない
    for v in values:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError("values の要素は int または float で指定してください")
        # nan と inf は平均を汚すため拒否する
        if isinstance(v, float) and not math.isfinite(v):
            raise ValueError("values の要素は有限な値である必要があります")
    # 窓幅は 1 以上にする。0 以下では窓の平均が定義できない
    if window < 1:
        raise ValueError("window は 1 以上である必要があります")
    # 空リストは窓を置けないが、呼び出し側が空判定を別に書かなくて済むよう、エラーにせず [] を返す
    if not values:
        return []
    # 窓が一つも揃わない時は、黙って空を返すと原因が分からないため ValueError にする
    if window > len(values):
        raise ValueError("window は要素数以下である必要があります")
    # 先頭から 1 つずつずらして窓の平均を取る
    # 窓ごとに sum を取り直すので、累積和の誤差が積もらない
    result: list[float] = []
    for start in range(len(values) - window + 1):
        chunk = values[start:start + window]
        result.append(sum(chunk) / window)
    return result
