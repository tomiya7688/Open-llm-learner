# 判断: コントラスト比は 1 以上の有限な数だけを受け付ける。小数 2 桁は Python の format による丸めを使う。bool は数値として扱わず TypeError とする。
import math


# {"責務": "色のコントラスト比を表示用の「N.NN:1」の文字列にする", "処理": "ratio を小数 2 桁で整形し、末尾に「:1」を付けて返す", "引数": {"ratio": "コントラスト比。1 以上の有限な int または float"}, "戻り値": "「N.NN:1」形式の文字列", "エラー": {"TypeError": "ratio が数値でない（bool を含む）", "ValueError": "ratio が 1 未満、または有限でない"}}
def neo_color_contrast_text(ratio: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")
    # 有限な値で 1 以上であることを確認する（NaN と無限大は弾く）
    if not math.isfinite(ratio):
        raise ValueError("ratio は有限な値である必要があります")
    if ratio < 1:
        raise ValueError("ratio は 1 以上である必要があります")
    # 小数 2 桁に整形し、比の表記「:1」を付ける
    return f"{ratio:.2f}:1"
