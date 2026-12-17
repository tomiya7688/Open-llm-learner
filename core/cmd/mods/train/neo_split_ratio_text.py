# 判断: 割合が 0.01 未満・0.5 超、または有限でない値は ValueError にする。検証の件数は四捨五入後に最低 1 件とし、学習は 10 から検証を引いた数にする。
import math

# 比を表す合計の数。学習と検証の数字がこの値になるように整数へ丸める
TOTAL_PARTS = 10
# 受け付ける検証割合の範囲。0.5 を超えると学習より検証が多くなるため上限にする
MIN_RATIO = 0.01
MAX_RATIO = 0.5


# {"責務": "検証データの割合を学習と検証の比の文字列にする", "処理": "型と範囲を確認し、割合に 10 を掛けて四捨五入した検証の数（最低 1）を求め、残りを学習の数として並べる", "引数": {"val_ratio": "検証データの割合。0.01 以上 0.5 以下の int または float（bool は不可）"}, "戻り値": "学習と検証の比の文字列（例: 学習 8 : 検証 2）", "エラー": {"TypeError": "val_ratio が数値でない、または bool", "ValueError": "val_ratio が 0.01 未満・0.5 超、または有限な値でない"}}
def split_ratio_text(val_ratio: float) -> str:
    # bool は int として通ってしまうため、数値の型判定の前に除外する
    if isinstance(val_ratio, bool) or not isinstance(val_ratio, (int, float)):
        raise TypeError("val_ratio は数値で指定してください")

    # NaN や無限大は大小比較の結果が分かりにくいので、範囲の確認より先に弾く
    if not math.isfinite(val_ratio):
        raise ValueError("val_ratio は有限な値である必要があります")
    if val_ratio < MIN_RATIO or val_ratio > MAX_RATIO:
        raise ValueError("val_ratio は 0.01 以上 0.5 以下である必要があります")

    # 0.15 × 10 のような計算は 1.4999… になりやすい。9 桁で丸めてから四捨五入し、誤差で結果がずれないようにする
    scaled = round(val_ratio * TOTAL_PARTS, 9)
    # Python の round() は偶数丸めになるため使わず、.5 は切り上げる
    val_parts = math.floor(scaled + 0.5)
    # 0.01 のような小さい割合でも検証は 1 件以上にする（0 件の検証データを作らないため）
    val_parts = max(1, val_parts)
    train_parts = TOTAL_PARTS - val_parts
    return f"学習 {train_parts} : 検証 {val_parts}"
