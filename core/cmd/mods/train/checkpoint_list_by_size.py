# チェックポイントの一覧を容量順に並べる（Q105）。名前と容量の対応を受け取り、大きいものから並べた組の一覧を返す。
# 外部への通信・ファイルの読み書きは行わない（純粋な関数として、容量の値だけから結果を決める）。
# {"責務":{"module":"名前と容量の対応を大きい順（同じ大きさは名前の昇順）の一覧にする"},
#  "処理":["list_checkpoints_by_size: 辞書の型と各値を検査し、大きい順・名前の昇順で並べる"],
#  "補足":"保存容量に余裕が少ない利用者が、どの学習結果が場所を取っているかを一目で見られるようにする。"}


# {"責務":{"list_checkpoints_by_size":"チェックポイントの名前と容量の対応を、容量の大きい順（同じ大きさは名前の昇順）に並べた組の一覧にする"},
#  "処理":["sizes が辞書か確かめる","各名前が文字列か、各容量が 0 以上の int（bool を除く）か確かめる","容量の大きい順、同じ大きさなら名前の昇順で並べる"],
#  "引数":{"sizes":"キーがチェックポイント名（str）、値が容量（バイト数の int、0 以上）の辞書"},
#  "戻り値":{"list[tuple[str, int]]":"(名前, 容量) の組の一覧。空の辞書なら空の一覧"},
#  "副作用":"なし。引数の辞書は変更しない。",
#  "エラー":"sizes が dict でなければ TypeError。名前が str でない時は TypeError。値が int でない（bool を含む）か 0 未満の時は ValueError。",
#  "補足":"bool は int の部分型なので、True や False は容量として受け付けない。"}
def list_checkpoints_by_size(sizes):
    # 辞書でなければ、並べ替えの前に型の誤りとして拒否する
    if not isinstance(sizes, dict):
        raise TypeError("sizes は dict で指定してください")

    # 先に全件を検査し、一件でも不正なら一部だけ並べた結果を返さない
    for name, size in sizes.items():
        if not isinstance(name, str):
            raise TypeError("チェックポイント名は str で指定してください")
        # bool は int の部分型のため、明示的に除外する
        if isinstance(size, bool) or not isinstance(size, int):
            raise ValueError("容量は int で指定してください")
        if size < 0:
            raise ValueError("容量は 0 以上で指定してください")

    # 容量は大きい順にするため符号を反転し、同じ大きさの時は名前の昇順になるようにする
    ordered = sorted(sizes.items(), key=lambda item: (-item[1], item[0]))
    return [(name, size) for name, size in ordered]
