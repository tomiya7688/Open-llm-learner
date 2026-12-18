# 判断: 候補は空白だけの要素を飛ばし、最初に残った要素の前後の空白を除いて返す。空リストや全部空の場合は ValueError とする。型違いは TypeError とする。


# {"責務": "キャプション候補から空でない最初の候補を選ぶ", "処理": "候補を先頭から見て、前後の空白を除いて空でない最初の要素を返す。全部空なら ValueError", "引数": {"captions": "キャプションの候補（list[str]、空でないこと）"}, "戻り値": "選んだ候補（前後の空白を除いた str）", "エラー": {"TypeError": "captions が list でない、または要素が str でない", "ValueError": "captions が空、または全部空白だけ"}}
def neo_caption_pick(captions: list) -> str:
    # 型を先に確認する
    if not isinstance(captions, list):
        raise TypeError("captions は list で指定してください")
    for item in captions:
        if not isinstance(item, str):
            raise TypeError("captions の要素は str で指定してください")
    # 空リストは選べないので拒否する
    if len(captions) == 0:
        raise ValueError("captions は空でない必要があります")
    # 空白だけの候補を飛ばし、最初に残った候補を返す
    for item in captions:
        stripped = item.strip()
        if stripped != "":
            return stripped
    raise ValueError("空でないキャプションがありません")
