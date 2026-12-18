# 判断: 残り分は整数に切り上げる（残りが 0.1 分でも「残り約 1 分」と表示し、早すぎる完了表示を避ける）。0 は「まもなく完了」とする。負または有限でない値は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "学習の残り時間を日本語の一行にする", "処理": "残り分を切り上げた整数にし、0 なら「まもなく完了」、それ以外は「残り約 N 分」の形で返す", "引数": {"minutes": "残りの分。0 以上の有限な数"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "minutes が数値でない（bool を含む）", "ValueError": "minutes が負または有限でない"}}
def neo_train_eta_text(minutes: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(minutes, bool) or not isinstance(minutes, (int, float)):
        raise TypeError("minutes は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(minutes, float) and not math.isfinite(minutes):
        raise ValueError("minutes は有限な値である必要があります")
    if minutes < 0:
        raise ValueError("minutes は 0 以上である必要があります")
    # 残りが 0 のときは完了間際の表示にする
    if minutes == 0:
        return "まもなく完了"
    # 分は切り上げて表示する
    return f"残り約 {math.ceil(minutes)} 分"
