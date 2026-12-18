# 判断: 最小値が複数あれば最初の位置を採る。値は小数 4 桁に丸める。空の一覧、非数、有限でない値は ValueError または TypeError とする。
import math


# {"責務": "損失の一覧から最良の値と、そのステップを日本語の一行にする", "処理": "最小値とその位置（0 始まり）を求め、位置+1 をステップ番号として「最良 0.1234（ステップ N）」の形で返す", "引数": {"losses": "損失の一覧（list[float]）。空でなく、各要素は有限な数"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "losses が list でない、または要素が数値でない（bool を含む）", "ValueError": "losses が空、または要素が有限でない"}}
def neo_best_loss_text(losses: list) -> str:
    # 型を先に確認する（一覧と各要素は bool を数値として扱わない）
    if not isinstance(losses, list):
        raise TypeError("losses は list で指定してください")
    for value in losses:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("losses の要素は数値で指定してください")
    # 値の範囲を確認する
    if len(losses) == 0:
        raise ValueError("losses は空でない必要があります")
    for value in losses:
        if not math.isfinite(value):
            raise ValueError("losses の要素は有限な値である必要があります")
    # 最小値の最初の位置を採り、ステップ番号は 1 始まりにする
    best_index = min(range(len(losses)), key=lambda i: losses[i])
    best_value = losses[best_index]
    step = best_index + 1
    return f"最良 {best_value:.4f}（ステップ {step}）"
