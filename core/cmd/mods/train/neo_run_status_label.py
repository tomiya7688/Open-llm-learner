# 判断: 純粋関数。副作用なし。
# {"責務": "実行の状態を日本語の表示名にする", "処理": "queued・running・succeeded・failed・canceled をそれぞれ「待機」「実行中」「成功」「失敗」「取消」に対応させる", "引数": {"status": "実行の状態（str）"}, "戻り値": "日本語の表示名（str）", "エラー": {"TypeError": "status が str でない（bool を含む）", "ValueError": "5 種類以外の文字列"}}
def run_status_label(status: str) -> str:
    # 型を先に確認する（bool は str として扱わない）
    if not isinstance(status, str):
        raise TypeError("status は str で指定してください")
    # 状態の名前と表示名の対応表（仕様の 5 件のみ）
    labels = {
        "queued": "待機",
        "running": "実行中",
        "succeeded": "成功",
        "failed": "失敗",
        "canceled": "取消",
    }
    # 対応表に無い状態は ValueError にする
    if status not in labels:
        raise ValueError("status は queued・running・succeeded・failed・canceled のいずれかにしてください")
    return labels[status]
