# 判断: 温度は下限を仕様で定めないため、範囲の検査は NaN や無限大を ValueError にするだけとする。bool は TypeError とする。
import math

# 高温とみなす下限（℃）。仕様で固定する定数
_HIGH_TEMP_CELSIUS = 85


# {"責務": "温度が高温の基準未満かを判定する", "処理": "celsius が 85 未満なら ok を真にし、85 以上なら problems に「高温」を入れる", "引数": {"celsius": "温度（℃。float か int。有限な値）"}, "戻り値": "ok（真偽値）と problems（文字列のリスト）を持つ辞書", "エラー": {"TypeError": "celsius が数値でない（bool を含む）", "ValueError": "celsius が有限でない（NaN や無限大）"}}
def neo_temp_check(celsius: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(celsius, bool) or not isinstance(celsius, (int, float)):
        raise TypeError("celsius は数値で指定してください")
    # 有限な値だけを受け付ける（NaN は比較が偽になり誤判定するため）
    if not math.isfinite(celsius):
        raise ValueError("celsius は有限な値である必要があります")
    # 基準未満なら ok、以上なら問題を 1 件入れる
    if celsius < _HIGH_TEMP_CELSIUS:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["高温"]}
