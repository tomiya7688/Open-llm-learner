# 判断: 60 分未満は分、24 時間未満は時間（分を 60 で割った商）、それ以外は日（分を 1440 で割った商）で表示する。小数は使わない。
# {"責務": "チェックポイントの作成からの経過時間を日本語の相対表示にする", "処理": "経過分を単位ごとに割り切れる商で表し、「N 分前」「N 時間前」「N 日前」のいずれかの文字列にする", "引数": {"age_minutes": "作成からの経過分（int, 0 以上）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "age_minutes が int でない（bool を含む）", "ValueError": "age_minutes が負"}}
def checkpoint_age_text(age_minutes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(age_minutes, bool) or not isinstance(age_minutes, int):
        raise TypeError("age_minutes は int で指定してください")
    # 負の経過時間は扱わない
    if age_minutes < 0:
        raise ValueError("age_minutes は 0 以上である必要があります")
    # 単位を大きい順に決める（60 分未満は分、24 時間未満は時間、それ以外は日）
    if age_minutes < 60:
        return f"{age_minutes} 分前"
    if age_minutes < 24 * 60:
        return f"{age_minutes // 60} 時間前"
    return f"{age_minutes // (24 * 60)} 日前"
