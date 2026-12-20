"""推論時の打ち切り判定を行う純粋関数を提供するモジュール。

トークン予算に達したか、または確信度が閾値以上かを判定する。
画面・学習本体からは呼び出さず、単体で検査できる判定だけを持つ。
標準ライブラリのみに依存する。
"""

import math


# should_stop_inference
# {
#   "責務": "生成中のトークン数と確信度から、推論を打ち切るかどうかを判定する。",
#   "処理": "引数を検証した後、tokens_used が budget 以上なら打ち切る。予算内なら confidence が threshold 以上の場合に打ち切り、それ以外は継続する。",
#   "引数": {
#     "tokens_used": "これまでに生成したトークン数（0 以上の int）。",
#     "budget": "トークン予算（1 以上の int）。",
#     "confidence": "現在の確信度（0 以上 1 以下の有限な数）。",
#     "threshold": "打ち切りとみなす確信度の下限（0 以上 1 以下の有限な数）。"
#   },
#   "戻り値": "打ち切るなら True、継続するなら False。",
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "tokens_used が負、budget が 1 未満、confidence または threshold が 0〜1 の外や有限でない場合は ValueError。int・float 以外の型（bool を含む）は TypeError。",
#   "補足": "予算到達を確信度より先に判定する。bool は int の部分型だが、数値として不正なので TypeError にする。"
# }
def should_stop_inference(tokens_used: int, budget: int, confidence: float, threshold: float) -> bool:
    # 型は値の検証より先に確かめる。bool は数値として扱わない。
    if isinstance(tokens_used, bool) or not isinstance(tokens_used, int):
        raise TypeError("tokens_used は int で指定してください")
    if isinstance(budget, bool) or not isinstance(budget, int):
        raise TypeError("budget は int で指定してください")
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        raise TypeError("confidence は float で指定してください")
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise TypeError("threshold は float で指定してください")

    # 値の範囲は不正な値を判定に入れないよう先に検証する。
    if tokens_used < 0:
        raise ValueError("tokens_used は 0 以上で指定してください")
    if budget < 1:
        raise ValueError("budget は 1 以上で指定してください")
    if not math.isfinite(confidence) or not 0 <= confidence <= 1:
        raise ValueError("confidence は 0 以上 1 以下の有限な数で指定してください")
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("threshold は 0 以上 1 以下の有限な数で指定してください")

    # 予算に達していれば確信度に関係なく打ち切る。
    if tokens_used >= budget:
        return True
    # 予算内では、確信度が閾値以上なら打ち切る。
    return confidence >= threshold
