# 判断: 損失が大きすぎて exp が表現できない場合（オーバーフロー）も範囲外として ValueError にする。負の損失と有限でない値も ValueError とする。
import math


# {"責務": "損失から困惑度 PPL の表示文字列を作る", "処理": "損失の指数関数を求め、小数 2 桁の「PPL 12.34」の形にする", "引数": {"loss": "損失。0 以上の有限な float または int（bool 不可）"}, "戻り値": "「PPL 小数 2 桁」の形の文字列", "エラー": {"TypeError": "loss が数値でない（bool を含む）", "ValueError": "loss が負、有限でない、または exp が表現できない大きさ"}}
def perplexity_text_u8428(loss: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(loss, bool) or not isinstance(loss, (int, float)):
        raise TypeError("loss は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(loss, float) and not math.isfinite(loss):
        raise ValueError("loss は有限な値である必要があります")
    if loss < 0:
        raise ValueError("loss は 0 以上である必要があります")
    # 指数関数が大きすぎる場合は範囲外として扱う
    try:
        ppl = math.exp(loss)
    except OverflowError:
        raise ValueError("loss が大きすぎて困惑度を計算できません")
    return f"PPL {ppl:.2f}"
