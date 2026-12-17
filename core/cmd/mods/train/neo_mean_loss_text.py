# 判断: 平均は単純な算術平均とし、表示は小数第4位で固定する。要素の bool は数値として扱わない。


# {"責務": "損失の数値リストの平均を小数第4位の文字列にする", "処理": "型と件数、各要素の型を確認し、算術平均を小数第4位の文字列に整える", "引数": {"losses": "損失の数値（int または float）のリスト。要素 1 件以上"}, "戻り値": "平均を小数第4位で表した文字列（例: 1.5000）", "エラー": {"TypeError": "losses が list でない、または要素が int・float でない（bool を含む）", "ValueError": "losses が空"}}
def mean_loss_text(losses: list) -> str:
    # 入れ物の型を先に確認する
    if not isinstance(losses, list):
        raise TypeError("losses は list で指定してください")
    # 空の入力は平均が定まらないため拒否する
    if len(losses) == 0:
        raise ValueError("losses は 1 件以上必要です")
    # 各要素が数値かを確認する（bool は int の一種だが数値として扱わない）
    for value in losses:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("losses の要素は数値で指定してください")
    mean = sum(losses) / len(losses)
    return f"{mean:.4f}"
