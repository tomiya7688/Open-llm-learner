# 文字数の制限の確認（U2317）。一行の文字数の上限と、総行数の上限を確かめ、超過した行を説明する。
# 文字数は unicodedata.normalize("NFC") の後の len で数える（結合文字は一字として数える）。
# 全角と半角は区別せず、どちらも 1 文字として数える。標準ライブラリだけを使う。
# {"責務":{"module":"一行の文字数の上限・総行数の上限の確認と、改行を除いた文字数の計数を行う"},
#  "処理":["_normalize_line: 行を NFC に正規化する","_check_limit: 上限の引数（整数で 1 以上）を検査する","_check_lines_arg: 行のリストを検査する","check_lines: 一行ごとの超過と総行数の超過を調べ、結果と表示文を返す","count_chars: 改行を除いた文字数を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unicodedata


# {"責務":{"_normalize_line":"一行の文字列を NFC に正規化する"},
#  "処理":["unicodedata.normalize で NFC に変換する"],
#  "引数":{"text":"正規化する文字列"},
#  "戻り値":"NFC に正規化した文字列",
#  "エラー":{}}
def _normalize_line(text):
    # 結合文字（濁点などの組み合わせ）を一字にそろえて数えられるようにする
    return unicodedata.normalize("NFC", text)


# {"責務":{"_check_limit":"上限の引数が整数で 1 以上であることを確かめる"},
#  "処理":["bool を含む整数以外を拒否する","1 未満を拒否する"],
#  "引数":{"name":"エラー文に出す引数名","value":"検査する上限の値"},
#  "戻り値":"検査した値",
#  "エラー":{"ValueError":"整数でない、または 1 未満の場合"}}
def _check_limit(name, value):
    # bool は整数の部品だが、上限の値としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + " は整数で指定してください")
    # 上限は 1 以上でなければ、どの行も超過するか検査にならない
    if value < 1:
        raise ValueError(name + " は 1 以上で指定してください")
    return value


# {"責務":{"_check_lines_arg":"行のリストが文字列の並びであり、改行を含まないことを確かめる"},
#  "処理":["文字列そのものを拒否する","反復できない値を拒否する","各要素が文字列か、改行を含まないかを確かめる"],
#  "引数":{"lines":"検査する行のリスト"},
#  "戻り値":"要素を並べ替えずに持った行のリスト",
#  "エラー":{"ValueError":"文字列でない、反復できない、要素が文字列でない、または改行を含む場合"}}
def _check_lines_arg(lines):
    # 文字列は反復すると一文字ずつになるので、行のリストとして受け付けない
    if isinstance(lines, (str, bytes)) or not hasattr(lines, "__iter__"):
        raise ValueError("lines は文字列のリストで指定してください")
    result = []
    for line in lines:
        # 各行は文字列でなければ文字数を数えられない
        if not isinstance(line, str):
            raise ValueError("lines の要素は文字列で指定してください")
        # 改行を含む要素は行の区切りが曖昧になるので拒否する
        if "\n" in line or "\r" in line:
            raise ValueError("lines の要素に改行を含めないでください")
        result.append(line)
    return result


# {"責務":{"check_lines":"各行が一行の上限以内か、総行数が上限以内かを確かめ、超過を説明する"},
#  "処理":["上限の引数を検査する","行のリストを検査する","各行を NFC に正規化して文字数を数え、上限を超えた行を集める","総行数が上限を超えるかを判定する","ok と日本語の複数行の表示文を作る"],
#  "引数":{"lines":"文字列のリスト（改行で区切った行）","max_chars":"一行の文字数の上限（1 以上の整数）","max_lines":"総行数の上限（1 以上の整数）"},
#  "戻り値":"{\"ok\": 超過が無いか, \"too_long\": [{\"line_no\": 1 始まりの行番号, \"chars\": 文字数, \"over_by\": 超過した文字数}], \"too_many_lines\": 総行数が上限を超えるか, \"display\": 日本語の複数行}",
#  "エラー":{"ValueError":"max_chars・max_lines が 1 未満や整数でない、または lines が文字列のリストでない場合"}}
def check_lines(lines, max_chars, max_lines):
    max_chars = _check_limit("max_chars", max_chars)
    max_lines = _check_limit("max_lines", max_lines)
    rows = _check_lines_arg(lines)

    # 上限を超えた行を、行番号と文字数と超過分を添えて集める
    too_long = []
    for index, line in enumerate(rows, start=1):
        chars = len(_normalize_line(line))
        if chars > max_chars:
            too_long.append({"line_no": index, "chars": chars, "over_by": chars - max_chars})

    # 総行数が上限を超えたかどうかを判定する
    too_many_lines = len(rows) > max_lines
    ok = not too_long and not too_many_lines
    display = _make_display(too_long, too_many_lines, len(rows), max_chars, max_lines, ok)
    return {"ok": ok, "too_long": too_long, "too_many_lines": too_many_lines, "display": display}


# {"責務":{"_make_display":"確認結果から日本語の複数行の表示文を作る"},
#  "処理":["超過が無ければ上限内であることを一行で返す","超過した行を行ごとに並べる","総行数の超過があれば一行足す"],
#  "引数":{"too_long":"上限を超えた行の一覧","too_many_lines":"総行数が上限を超えるか","total":"総行数","max_chars":"一行の上限","max_lines":"総行数の上限","ok":"超過が無いか"},
#  "戻り値":"改行で区切った日本語の表示文",
#  "エラー":{}}
def _make_display(too_long, too_many_lines, total, max_chars, max_lines, ok):
    # 超過が無い時は、上限内であることだけを返す
    if ok:
        return "問題なしです（{}行、一行{}文字・{}行の上限内）".format(total, max_chars, max_lines)
    parts = []
    for item in too_long:
        parts.append("{}行目: {}文字（上限{}文字を{}文字超過）".format(
            item["line_no"], item["chars"], max_chars, item["over_by"]))
    if too_many_lines:
        parts.append("行数: {}行（上限{}行を{}行超過）".format(
            total, max_lines, total - max_lines))
    return "\n".join(parts)


# {"責務":{"count_chars":"改行を除いた文字数を、NFC に正規化してから数える"},
#  "処理":["文字列でなければ拒否する","改行（CR・LF）を取り除く","NFC に正規化してから len で数える"],
#  "引数":{"text":"数える文字列"},
#  "戻り値":"改行を除いた文字数（空白も数える）",
#  "エラー":{"ValueError":"text が文字列でない場合"}}
def count_chars(text):
    # 文字列でなければ文字数を数えられない
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")
    # 改行は文字数に含めないので、取り除いてから数える
    stripped = text.replace("\r", "").replace("\n", "")
    return len(_normalize_line(stripped))
