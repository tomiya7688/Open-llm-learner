# 判断: 純粋関数。副作用なし。
# 画像の指示の強さ（float）を「強さ N.N」の表示文字列にする。

# 指示の強さの下限と上限
_MIN_GUIDANCE = 1.0
_MAX_GUIDANCE = 20.0


# {"責務":"引数が bool でない float であることを確かめる","処理":"float 以外と bool を TypeError にする","引数":{"value":"検査する値","name":"エラー文に使う引数名"},"戻り値":"なし（問題があれば例外）","エラー":{"TypeError":"float 以外、または bool"}}
def _require_float(value, name: str) -> None:
    # bool は int の部分類で float ではないが、念のため明示的に型を確かめる
    if isinstance(value, bool) or not isinstance(value, float):
        raise TypeError(f"{name} は float で指定してください")


# {"責務":"画像の指示の強さを「強さ N.N」の表示文字列にする","処理":"型を検査し、範囲外なら ValueError にし、範囲内なら小数 1 桁で「強さ N.N」を返す","引数":{"guidance":"画像の指示の強さ（float、1.0 以上 20.0 以下）"},"戻り値":"「強さ N.N」の形の文字列","エラー":{"TypeError":"guidance が float 以外、または bool","ValueError":"guidance が 1.0 未満または 20.0 超、または NaN"}}
def neo_chat_image_guidance_text(guidance: float) -> str:
    # 型を先に確かめる
    _require_float(guidance, "guidance")
    # 範囲外（NaN を含む）は仕様外の値として例外にする
    if not (_MIN_GUIDANCE <= guidance <= _MAX_GUIDANCE):
        raise ValueError(f"guidance は {_MIN_GUIDANCE} 以上 {_MAX_GUIDANCE} 以下で指定してください")
    return f"強さ {guidance:.1f}"
