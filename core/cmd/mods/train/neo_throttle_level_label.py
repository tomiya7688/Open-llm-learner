# 判断: 絞り方は none・light・heavy の三種類だけを受け付ける。文字列以外は型違いとして TypeError、文字列でも三種類以外は ValueError とする。


# {"責務": "絞り方の識別子を日本語の表示名にする", "処理": "level が none・light・heavy のいずれかなら「絞らない」「軽く絞る」「強く絞る」を返す", "引数": {"level": "絞り方。none・light・heavy のいずれかの str"}, "戻り値": "表示用の日本語の文字列", "エラー": {"TypeError": "level が str でない", "ValueError": "level が三種類のいずれでもない"}}
def neo_throttle_level_label(level: str) -> str:
    # 型を先に確認する
    if not isinstance(level, str):
        raise TypeError("level は str で指定してください")
    # 識別子と表示名の対応を引く
    labels = {
        "none": "絞らない",
        "light": "軽く絞る",
        "heavy": "強く絞る",
    }
    if level not in labels:
        raise ValueError("level は none・light・heavy のいずれかである必要があります")
    return labels[level]
