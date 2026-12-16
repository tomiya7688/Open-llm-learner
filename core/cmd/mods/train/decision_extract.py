# 会議の決定事項の抜き出し（U4219）。メモの行の列から、目印の語を含む行だけを入力の順に返す。
# 行の文字列は変更せず、そのまま返す。目印の語は空でない文字列に限る（推測で語を補わない）。
# 外部接続や保存は行わず、引数だけで計算する。
# {"責務":{"module":"メモの行から決定の行を抜き出す"},
#  "処理":["_check_str_list: 行・目印が文字列の列か検査する","extract_decisions: 目印の語を含む行を入力順に集める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}


# {"責務":{"_check_str_list":"値が文字列の列かを検査し、列にして返す"},
#  "処理":["列（list・tuple）かを確かめる","各要素が文字列かを確かめる","空でない必要がある場合は空文字を拒否する","list にして返す"],
#  "引数":{"values":"検査する値","name":"エラー文に出す項目名","non_empty":"各要素が空文字でないことを要求するか"},
#  "戻り値":"検査済みの文字列の list",
#  "エラー":{"ValueError":"列でない・文字列でない要素がある・空文字が許されない場合"}}
def _check_str_list(values, name, non_empty):
    if not isinstance(values, (list, tuple)):
        raise ValueError(f"{name} は列で指定してください")
    for i, v in enumerate(values, start=1):
        if not isinstance(v, str):
            raise ValueError(f"{name} の {i} 番目は文字列で指定してください")
        # 目印の空文字は全行に当たってしまうので拒否する
        if non_empty and v == "":
            raise ValueError(f"{name} の {i} 番目は空でない文字列で指定してください")
    return list(values)


# {"責務":{"extract_decisions":"メモの行から、目印の語を含む決定の行を抜き出す"},
#  "処理":["行と目印を検査する","目印が一つも無い場合は ValueError にする","各行に目印のいずれかが含まれるか調べる","含む行を入力の順に集めて返す"],
#  "引数":{"lines":"メモの行の列（文字列）","markers":"決定を示す目印の語の列"},
#  "戻り値":{"result":"目印を含む行の list（入力の順・文字列はそのまま）"},
#  "エラー":{"ValueError":"lines・markers が列でない、文字列でない、目印が空の場合"}}
def extract_decisions(lines, markers):
    lines = _check_str_list(lines, "lines", non_empty=False)
    markers = _check_str_list(markers, "markers", non_empty=True)
    # 目印が無いと何を抜き出すか決まらないので拒否する
    if len(markers) == 0:
        raise ValueError("markers は 1 つ以上指定してください")
    result = []
    for line in lines:
        # 目印のどれか一つを含めば決定の行とする
        if any(marker in line for marker in markers):
            result.append(line)
    return result
