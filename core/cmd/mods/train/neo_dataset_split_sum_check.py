# 判断: 分割比の合計は浮動小数の誤差を見込んで 1e-6 以内なら 1.0 とみなす。要素が 2 件未満、負、または有限でない場合は ValueError とする。
import math


# {"責務": "データ分割比の合計が 1.0 かを検査する", "処理": "型と範囲を確かめ、合計が 1.0 から 1e-6 以内かを判定する", "引数": {"ratios": "分割比の list（float または int、2 件以上、各 0 以上）"}, "戻り値": "{ok: bool, problems: list[str]} の辞書", "エラー": {"TypeError": "ratios が list でない、または要素が数値でない（bool を含む）", "ValueError": "要素が 2 件未満、負、または有限でない"}}
def neo_dataset_split_sum_check(ratios: list) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if not isinstance(ratios, list):
        raise TypeError("ratios は list で指定してください")
    for r in ratios:
        if isinstance(r, bool) or not isinstance(r, (int, float)):
            raise TypeError("ratios の要素は数値で指定してください")
    # 値の範囲を確認する
    if len(ratios) < 2:
        raise ValueError("ratios は 2 件以上である必要があります")
    for r in ratios:
        if not math.isfinite(r):
            raise ValueError("ratios の要素は有限な値である必要があります")
        if r < 0:
            raise ValueError("ratios の要素は 0 以上である必要があります")
    # 合計が 1.0 から 1e-6 以内なら正常とする
    if abs(sum(ratios) - 1.0) <= 1e-6:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["分割比の合計が 1 ではない"]}
