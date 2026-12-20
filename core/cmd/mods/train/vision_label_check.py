# 画像のクラス名（ラベル）を検査する純粋な関数。
# 空の名前・重複・長すぎる名前を問題として返す。文字列の比較だけを行い、画面や学習本体には関わらない。標準ライブラリだけを使う。


# {"責務":{"_check_max_len":"最大の長さが 1 以上の int（bool を除く）かを検査する"},
#  "処理":["bool でないかを確かめる","int かを確かめる","1 以上かを確かめる"],
#  "引数":{"max_len":"検査する最大の長さ"},
#  "戻り値":"なし（問題があれば例外）",
#  "副作用":"なし",
#  "エラー":{"ValueError":"max_len が int でない・bool・1 より小さい場合"}}
def _check_max_len(max_len):
    # bool は int の派生なので先に除く
    if isinstance(max_len, bool) or not isinstance(max_len, int):
        raise ValueError("max_len は int で指定してください")
    if max_len < 1:
        raise ValueError("max_len は 1 以上で指定してください")


# {"責務":{"_check_labels_type":"labels が list で、各要素が str かを検査する"},
#  "処理":["labels が list かを確かめる","各要素が str かを確かめる"],
#  "引数":{"labels":"検査するラベルの一覧"},
#  "戻り値":"なし（問題があれば例外）",
#  "副作用":"なし",
#  "エラー":{"ValueError":"labels が list でない・要素が str でない場合"}}
def _check_labels_type(labels):
    # 列以外（tuple や文字列など）は拒否する
    if not isinstance(labels, list):
        raise ValueError("labels は list で指定してください")
    for label in labels:
        if not isinstance(label, str):
            raise ValueError("labels の要素は str で指定してください")


# {"責務":{"check_labels":"画像のクラス名の一覧から、空・重複・長すぎる名前の問題を求める"},
#  "処理":["型と max_len を検査する","各名前を先頭から順に見て、空（空白だけを含む）・長すぎる・既出の重複を問題にする","問題の文を出現順に集めて返す"],
#  "引数":{"labels":"検査するクラス名の list（各要素は str）","max_len":"名前の長さの上限（文字数、既定 64）"},
#  "戻り値":"問題の文の list。問題が無ければ空の list",
#  "副作用":"なし",
#  "エラー":{"ValueError":"labels が list でない・要素が str でない・max_len が 1 以上の int でない場合"}}
def check_labels(labels, max_len=64):
    _check_labels_type(labels)
    _check_max_len(max_len)
    problems = []
    # 既に出た名前（空でないもの）を覚え、二度目以降を重複とする
    seen = set()
    for index, label in enumerate(labels):
        # 空白だけの名前は空とみなす
        if label.strip() == "":
            problems.append(f"{index}番目: 名前が空です")
            continue
        if len(label) > max_len:
            problems.append(f"{index}番目: 名前が {max_len} 文字を超えています")
        if label in seen:
            problems.append(f"{index}番目: 名前が重複しています（{label}）")
        seen.add(label)
    return problems
