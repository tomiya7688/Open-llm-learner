# 判断: 未知の出どころは既定の表示へ逃がさず ValueError にする。型違い（bool を含む）は TypeError とする。
_LABELS = {"local": "この端末", "upload": "アップロード", "hub": "ハブから取得"}


# {"責務": "データの出どころを画面に出す日本語の表示名にする", "処理": "local・upload・hub の各値を「この端末」「アップロード」「ハブから取得」へ対応づける", "引数": {"source": "出どころ。local, upload, hub のいずれかの str"}, "戻り値": "表示名の文字列", "エラー": {"TypeError": "source が str でない（bool を含む）", "ValueError": "source が未知の値"}}
def neo_dataset_source_label(source: str) -> str:
    # 型を先に確認する（bool は str ではないため TypeError になる）
    if isinstance(source, bool) or not isinstance(source, str):
        raise TypeError("source は str で指定してください")
    # 対応表にない値は表示せず拒否する
    if source not in _LABELS:
        raise ValueError("source は local, upload, hub のいずれかです")
    return _LABELS[source]
