# 番号の検査と採番（U3606）。「接頭辞＋数字」の番号（例 "A-0012"）の重複と欠番を見つけ、次の空き番号を作る純粋な関数。
# ファイルや外部には触れず、標準ライブラリだけを使う。
import re

# 接頭辞（空白と数字を除く一文字以上）と、末尾の数字（ASCII の 0〜9 の一文字以上）に分ける。fullmatch で全体を照合する
_SERIAL_RE = re.compile(r"([^0-9\s]+)([0-9]+)")


# {"責務":"番号の文字列を接頭辞・数値・数字の桁数に分ける",
#  "処理":["str 以外を ValueError で拒否する","正規表現で接頭辞と数字の部分に分け、合わなければ ValueError で拒否する","数字の部分を int にし、桁数（ゼロ埋めの幅の元）と一緒に返す"],
#  "引数":{"s":"検査する番号の文字列（例 \"A-0012\"）"},
#  "戻り値":{"tuple":"(接頭辞, 数値, 数字の桁数) の三つ組"},
#  "エラー":{"ValueError":"str でない、接頭辞が無い、数字が無い、形が合わない場合"}}
def _parse(s):
    if not isinstance(s, str):
        raise ValueError("番号は文字列で指定してください")
    m = _SERIAL_RE.fullmatch(s)
    if m is None:
        raise ValueError(f"番号の形が合いません（接頭辞と数字の形にしてください）: {s!r}")
    prefix, digits = m.group(1), m.group(2)
    return prefix, int(digits), len(digits)


# {"責務":"番号の列を検査し、接頭辞ごとに分けて解析結果の並びを返す",
#  "処理":["items が list か tuple であることを確かめる","各要素を _parse で解析する","接頭辞の初出順に、(番号の文字列, 数値) の並びへ分ける"],
#  "引数":{"items":"番号の文字列の list か tuple"},
#  "戻り値":{"dict":"接頭辞を初出順に並べた辞書。値は (元の文字列, 数値, 桁数) の list"},
#  "副作用":"なし（引数を書き換えない）",
#  "エラー":{"ValueError":"items が list・tuple でない、または要素の形が合わない場合"}}
def _group(items):
    if not isinstance(items, (list, tuple)):
        raise ValueError("items は list か tuple で指定してください")
    groups = {}
    for s in items:
        prefix, num, width = _parse(s)
        groups.setdefault(prefix, []).append((s, num, width))
    return groups


# {"責務":"番号の列の重複と欠番を見つける",
#  "処理":["_group で接頭辞ごとに分け、形の合わない番号を ValueError で止める","同じ接頭辞と同じ数値の番号を重複とし、元の文字列の初出順で一覧にする（\"A-0012\" と \"A-12\" は同じ番号）","接頭辞ごとに最小の数値から最大の数値までを見て、無い数値を欠番として並べる","欠番は接頭辞ごとの最大の桁数でゼロ埋めした文字列にする"],
#  "引数":{"items":"番号の文字列の list か tuple（空でもよい）"},
#  "戻り値":{"dict":"duplicates（重複した元の文字列の list）と gaps（欠番の文字列の list）を持つ辞書。どちらも接頭辞の初出順、数値の昇順"},
#  "副作用":"なし（引数を書き換えない）",
#  "エラー":{"ValueError":"items が list・tuple でない、または要素の形が合わない場合"},
#  "補足":"欠番は各接頭辞の最小から最大の間だけを数える。番号の範囲の外（最小より前、最大より後）は見ない"}
def check_serials(items):
    groups = _group(items)
    duplicates = []
    gaps = []
    for prefix, entries in groups.items():
        seen = {}
        dup_done = set()
        for s, num, _ in entries:
            if num in seen:
                # 同じ数値が二度目以降に出た時、重複として一度だけ記録する
                if num not in dup_done:
                    duplicates.append(seen[num])
                    dup_done.add(num)
            else:
                seen[num] = s
        nums = sorted(seen)
        width = max(w for _, _, w in entries)
        present = set(nums)
        for n in range(nums[0], nums[-1] + 1):
            if n not in present:
                gaps.append(f"{prefix}{n:0{width}d}")
    return {"duplicates": duplicates, "gaps": gaps}


# {"責務":"同じ接頭辞の番号の列で、使われていない最小の番号をゼロ埋めの文字列で返す",
#  "処理":["width が 1 以上の int（bool を除く）であることを確かめる","items が空でなく、接頭辞が一つだけであることを確かめる","1 から順に使われていない数値を探す","見つけた数値を width の桁にゼロ埋めし、接頭辞を付けて返す"],
#  "引数":{"items":"番号の文字列の list か tuple（空は不可）","width":"ゼロ埋めの桁数（1 以上の int）"},
#  "戻り値":{"str":"次の空き番号（例 \"A-0013\"）"},
#  "副作用":"なし（引数を書き換えない）",
#  "エラー":{"ValueError":"items が空、接頭辞が複数ある、要素の形が合わない、width が 1 以上の int でない場合"},
#  "補足":"空き番号は、欠番を先に埋めるため、1 から見て最初に使われていない数値。桁が width を超える場合は、超えた桁のまま返す"}
def next_free(items, width):
    if isinstance(width, bool) or not isinstance(width, int) or width < 1:
        raise ValueError("width は 1 以上の int で指定してください")
    groups = _group(items)
    if len(groups) == 0:
        raise ValueError("接頭辞が決まらないので、items は 1 つ以上必要です")
    if len(groups) > 1:
        raise ValueError("items の接頭辞が複数あるので、次の番号を決められません")
    (prefix, entries), = groups.items()
    used = {num for _, num, _ in entries}
    n = 1
    while n in used:
        n += 1
    return f"{prefix}{n:0{width}d}"
