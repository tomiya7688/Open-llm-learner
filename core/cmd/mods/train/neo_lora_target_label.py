# 判断: 対象の表示名は仕様表の対応だけを返す。前後の空白や大文字小文字の違いは受け付けず、表に無い値は ValueError、str 以外は TypeError とする。


# {"責務": "LoRA の適用対象名を日本語の表示名にする", "処理": "attn・mlp・all の対応を辞書で引いて表示名を返す。対応が無ければ ValueError にする", "引数": {"target": "対象名。attn・mlp・all のいずれか"}, "戻り値": "表示名（「注意機構」「全結合層」「すべて」のいずれか）", "エラー": {"TypeError": "target が str でない", "ValueError": "target が attn・mlp・all のいずれでもない"}}
def neo_lora_target_label(target: str) -> str:
    # 型を先に確認する
    if not isinstance(target, str):
        raise TypeError("target は str で指定してください")
    # 仕様どおりの対応表で引く
    labels = {
        "attn": "注意機構",
        "mlp": "全結合層",
        "all": "すべて",
    }
    if target not in labels:
        raise ValueError("target は attn・mlp・all のいずれかである必要があります")
    return labels[target]
