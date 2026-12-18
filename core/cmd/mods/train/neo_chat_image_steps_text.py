# 判断: 純粋関数。副作用なし。
# 画像の手数（int）を「手数 N」の表示文字列にする。

# 手数の許す範囲（1 以上 100 以下と仮定する。仕様に範囲の記載がないため）
_MIN_STEPS = 1
_MAX_STEPS = 100


# {"責務":"整数の引数が bool でない int であることを確かめる","処理":"bool と int 以外を TypeError にする","引数":{"value":"検査する値","name":"エラー文に使う引数名"},"戻り値":"なし（問題があれば例外）","エラー":{"TypeError":"int 以外、または bool"}}
def _require_int(value, name: str) -> None:
    # bool は int の部分類なので、int 判定の前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")


# {"責務":"画像の手数を「手数 N」の表示文字列にする","処理":"型を検査し、範囲外なら ValueError にし、範囲内なら「手数 N」を返す","引数":{"steps":"画像の手数（int、1 以上 100 以下）"},"戻り値":"「手数 N」の形の文字列","エラー":{"TypeError":"steps が int 以外、または bool","ValueError":"steps が 1 未満または 100 超"}}
def neo_chat_image_steps_text(steps: int) -> str:
    # 型を先に確かめる
    _require_int(steps, "steps")
    # 範囲外は仕様外の値として例外にする
    if not (_MIN_STEPS <= steps <= _MAX_STEPS):
        raise ValueError(f"steps は {_MIN_STEPS} 以上 {_MAX_STEPS} 以下で指定してください")
    return f"手数 {steps}"
