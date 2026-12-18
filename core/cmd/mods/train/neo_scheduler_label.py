# 判断: 純粋関数。副作用なし。
# {"責務":"学習率の変え方を日本語の表示名にする","処理":"constant・linear・cosine をそれぞれ「一定」「直線的に減らす」「コサインで減らす」に変換する。他の文字列は ValueError にする","引数":{"kind":"学習率の変え方。constant・linear・cosine のいずれかの str"},"戻り値":"表示用の日本語の文字列","エラー":{"TypeError":"kind が str でない","ValueError":"kind が constant・linear・cosine のいずれでもない"}}
def neo_scheduler_label(kind: str) -> str:
    # 型を先に確認する
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    # 変換表（キーは仕様の英語名）
    labels = {
        "constant": "一定",
        "linear": "直線的に減らす",
        "cosine": "コサインで減らす",
    }
    # 表に無い値は受け付けない
    if kind not in labels:
        raise ValueError("kind は constant・linear・cosine のいずれかである必要があります")
    return labels[kind]
