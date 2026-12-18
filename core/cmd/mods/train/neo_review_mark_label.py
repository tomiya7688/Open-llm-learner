# 判断: 判定は pass・warn・fail の三つだけを受け付ける。大文字小文字は区別し、他の文字列は ValueError とする。型違いは TypeError とする。
# {"責務": "レビューの判定を日本語の表示名にする", "処理": "verdict を対応表で「合格」「注意」「不合格」に変換する", "引数": {"verdict": "判定（str）。pass・warn・fail のいずれか"}, "戻り値": "表示用の日本語（str）", "エラー": {"TypeError": "verdict が str でない", "ValueError": "verdict が pass・warn・fail のいずれでもない"}, "副作用": "なし"}
def neo_review_mark_label(verdict: str) -> str:
    # 型を先に確認する
    if not isinstance(verdict, str):
        raise TypeError("verdict は str で指定してください")
    # 判定の対応表（pass・warn・fail 以外は受け付けない）
    labels = {"pass": "合格", "warn": "注意", "fail": "不合格"}
    if verdict not in labels:
        raise ValueError("verdict は pass・warn・fail のいずれかである必要があります")
    return labels[verdict]
