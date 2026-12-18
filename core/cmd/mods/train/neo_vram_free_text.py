# 判断: 小数 1 桁は .5 を切り上げて十分の一単位に丸める。負または有限でない値は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "空き VRAM の容量を日本語の一行にする", "処理": "gb を小数 1 桁に四捨五入し、「空き VRAM N.N GB」の形で返す", "引数": {"gb": "空き VRAM（GB）。0 以上の有限な数"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "gb が数値でない、または bool である", "ValueError": "gb が負または有限でない"}}
def neo_vram_free_text(gb: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(gb, bool) or not isinstance(gb, (int, float)):
        raise TypeError("gb は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(gb, float) and not math.isfinite(gb):
        raise ValueError("gb は有限な値である必要があります")
    if gb < 0:
        raise ValueError("gb は 0 以上である必要があります")
    # 十分の一単位に切り上げ四捨五入し、整数部と小数 1 桁に分けて表示する
    tenths = math.floor(gb * 10 + 0.5)
    return f"空き VRAM {tenths // 10}.{tenths % 10} GB"
