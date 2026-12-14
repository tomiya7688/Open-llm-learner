#!/usr/bin/env python3
# 利用者像の「足りない要素の根拠」表を、設計書の見出しから読んで照合する（読み取りのみ）。設計書は書き換えない。
# {"責務":{"main":"docs/design の利用者像の設計書を走査し、根拠の表の行ごとに OK・要確認・リンク切れを一行で出す"},
#  "処理":["docs/design/user-personas-*.md を並べる","見出し「## 足りない要素の根拠」の直後の表を読む","行ごとに形式・根拠の語・リンク・実装済みの表示を確かめる","記号ごとに一行で出し、件数を最後に出す","要確認かリンク切れがあれば非ゼロで終わる"],
#  "引数":{"argv[0]":"設計書のフォルダ（省略時は docs/design）"},"戻り値":"終了コード（0 は全件 OK、1 は要確認かリンク切れがある）"}
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "docs/design"
HEADING = "## 足りない要素の根拠"
HEADER = ["記号", "足りない要素", "根拠（設計書）"]
OK, NEEDS, BROKEN = "OK", "要確認", "リンク切れ"
KEYWORDS = ("未実装", "未対応", "未定")
DONE_MARK = "実装済み"
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
SYMBOL_RE = re.compile(r"^([A-Za-z]+\d+)")
SEPARATOR_RE = re.compile(r"^\|\s*-+")


def split_row(line):
    # {"責務":{"split_row":"表の一行を、エスケープされていない | で列に分ける"},
    #  "処理":["前後の | を外す","| で分け、\\| は | に戻す","各列の前後の空白を落とす"],
    #  "引数":{"line":"表の一行（| で始まる）"},"戻り値":"列の文字列のリスト"}
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [cell.replace("\\|", "|").strip() for cell in re.split(r"(?<!\\)\|", body)]


def read_table(lines):
    # {"責務":{"read_table":"見出しの直後にある表の見出しと本文の行を取り出す"},
    #  "処理":["見出しの行を探す（無ければ None）","空行と見出しと表の間の説明文を飛ばし、| で始まる行を集める","表の後の文が来たら終わる","区切りの行（| ---）は除く"],
    #  "引数":{"lines":"設計書の全行のリスト"},"戻り値":"(見出し列のリスト, [(行番号, 列のリスト), ...]) または None"}
    start = None
    for index, line in enumerate(lines):
        if line.strip() == HEADING:
            start = index
            break
    if start is None:
        return None
    header, rows = None, []
    started = False
    for index in range(start + 1, len(lines)):
        line = lines[index]
        if not line.strip():
            continue
        if not line.lstrip().startswith("|"):
            # 見出しと表の間の説明文は飛ばす。表が始まった後に説明文が来たら表の終わり。
            if started:
                break
            continue
        started = True
        if SEPARATOR_RE.match(line.strip()):
            continue
        cells = split_row(line)
        if header is None:
            header = cells
        else:
            rows.append((index + 1, cells))
    return header or [], rows


def check_row(cells, lineno, doc_dir):
    # {"責務":{"check_row":"根拠の表の一行を確かめ、記号・判定・理由を返す"},
    #  "処理":["列の数が 3 つか確かめる","根拠の設計書へのリンクを探し、実在を確かめる","根拠に「未実装」「未対応」「未定」のいずれかがあるか確かめる","根拠に「実装済み」とある時は、記号の欄にも表示があるか確かめる"],
    #  "引数":{"cells":"行の列のリスト","lineno":"設計書の行番号（記号が無い時の名前に使う）","doc_dir":"設計書の置き場（リンクの基準）"},
    #  "戻り値":"(記号の名前, 判定（OK・要確認・リンク切れ）, 理由の文字列)"}
    if len(cells) != 3:
        first = SYMBOL_RE.match(cells[0]) if cells else None
        label = first.group(1) if first else f"{lineno}行目"
        return label, NEEDS, f"列が 3 つではありません（{len(cells)} 列）"
    symbol_cell, _element, basis = cells
    match = SYMBOL_RE.match(symbol_cell)
    label = match.group(1) if match else f"{lineno}行目"
    reasons = []
    status = OK
    links = LINK_RE.findall(basis)
    if not links:
        reasons.append("根拠に設計書へのリンクが無い")
        status = NEEDS
    for target in links:
        if re.match(r"^[a-zA-Z]+:", target):
            reasons.append(f"外部のリンクは検査できない: {target}")
            status = NEEDS if status == OK else status
            continue
        if not (doc_dir / target.split("#")[0]).exists():
            reasons.append(f"リンク先が見つからない: {target}")
            status = BROKEN
    if not any(word in basis for word in KEYWORDS):
        reasons.append("根拠に「未実装」「未対応」「未定」のいずれも無い")
        status = NEEDS if status == OK else status
    if DONE_MARK in basis and DONE_MARK not in symbol_cell:
        reasons.append("根拠に「実装済み」とあるが、記号の欄に表示が無い")
        status = NEEDS if status == OK else status
    return label, status, "、".join(reasons)


def check_file(path, doc_dir):
    # {"責務":{"check_file":"一つの設計書の根拠の表を全行確かめ、結果のリストを返す"},
    #  "処理":["見出しの表を読む（無ければ何もしない）","見出しの形式が違えば要確認を一件作る","行ごとに check_row を呼ぶ"],
    #  "引数":{"path":"設計書のパス","doc_dir":"設計書の置き場（リンクの基準）"},
    #  "戻り値":"(記号, 判定, 理由, ファイル名) のリスト（見出しが無いファイルは空のリスト）"}
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    table = read_table(lines)
    if table is None:
        return []
    header, rows = table
    name = Path(path).name
    results = []
    if header != HEADER:
        results.append((name, NEEDS, f"表の見出しの形式が違う: {header}", name))
    if not rows:
        results.append((name, NEEDS, "根拠の表に行が無い", name))
    for lineno, cells in rows:
        label, status, reason = check_row(cells, lineno, doc_dir)
        results.append((label, status, reason, name))
    return results


def check_all(design_dir):
    # {"責務":{"check_all":"利用者像の設計書をすべて走査し、全件の結果を返す"},
    #  "処理":["user-personas-*.md を名前順に並べる","各ファイルを check_file で照合する","対象が一件も無ければ要確認を一件作る"],
    #  "引数":{"design_dir":"設計書のフォルダ"},"戻り値":"(記号, 判定, 理由, ファイル名) のリスト"}
    files = sorted(Path(design_dir).glob("user-personas-*.md"))
    if not files:
        return [("(対象)", NEEDS, f"利用者像の設計書が見つからない: {design_dir}", "-")]
    results = []
    for path in files:
        results.extend(check_file(path, Path(design_dir)))
    return results


def main(argv):
    # {"責務":{"main":"全件を照合して一行ずつ表示し、件数を出す"},
    #  "処理":["引数の設計書のフォルダを決める（省略時は docs/design）","check_all の結果を記号ごとに一行で表示する","OK・要確認・リンク切れの件数を最後に表示する","要確認かリンク切れが一件でもあれば 1 を返す"],
    #  "引数":{"argv":"コマンドライン引数（先頭が設計書のフォルダ、省略可）"},"戻り値":"終了コード（0 または 1）"}
    design_dir = Path(argv[0]) if argv else DESIGN
    results = check_all(design_dir)
    counts = {OK: 0, NEEDS: 0, BROKEN: 0}
    for label, status, reason, name in results:
        counts[status] += 1
        tail = f"（{reason}）" if reason else ""
        print(f"{name} {label}: {status}{tail}")
    print(f"合計 {len(results)} 件: OK {counts[OK]}、要確認 {counts[NEEDS]}、リンク切れ {counts[BROKEN]}")
    return 0 if counts[NEEDS] == 0 and counts[BROKEN] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
