# 判断: 純粋関数。副作用なし。
# 再生成の方式を利用者向けの表示名にする。

# 再生成の方式と表示名の対応。表の文言どおりに扱う
_REGEN_LABELS = {
    "same": "同じ条件で",
    "vary": "少し変えて",
    "longer": "長めに",
}


# {"責務":"再生成の方式を表示名にする","処理":"型を検査し、対応表から表示名を引く。対応表に無い値は ValueError にする","引数":{"mode":"再生成の方式（str、same・vary・longer のどれか）"},"戻り値":"「同じ条件で」「少し変えて」「長めに」のどれか","エラー":{"TypeError":"mode が str 以外","ValueError":"mode が same・vary・longer 以外"}}
def neo_chat_regen_label(mode: str) -> str:
    # 文字列以外は対応表で引けないため、型で弾く
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    # 対応表に無い方式は仕様外として例外にする
    if mode not in _REGEN_LABELS:
        raise ValueError("mode は same・vary・longer のどれかで指定してください")
    return _REGEN_LABELS[mode]
