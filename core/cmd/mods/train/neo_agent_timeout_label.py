# 判断: 純粋関数。副作用なし。
# {"責務":"時間の上限の識別子を表示名に変える","処理":"str 型を確認し、short・normal・long をそれぞれ「短い」「標準」「長い」に対応させる","引数":{"mode":"時間の上限（str: short・normal・long）"},"戻り値":"表示名の str","エラー":{"TypeError":"mode が str でない場合","ValueError":"short・normal・long 以外の場合"}}
def neo_agent_timeout_label(mode):
    # 型を確認する
    if not isinstance(mode, str):
        raise TypeError("mode は str である必要があります")
    # 識別子と表示名の対応表（仕様に表示名の定めがないため、ここで定める）
    labels = {"short": "短い", "normal": "標準", "long": "長い"}
    if mode not in labels:
        raise ValueError("mode は short・normal・long のいずれかである必要があります")
    return labels[mode]
