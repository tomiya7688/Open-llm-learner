#!/usr/bin/env python3
# 利用者像の「足りない要素の根拠」表を、設計書の見出しから読んで照合する（読み取りのみ）。設計書は書き換えない。
# {"責務":{"main":"docs/design の利用者像の設計書を走査し、根拠の表の行ごとに OK・要確認・リンク切れを一行で出す。人物像の年齢も persona_ages_*.txt と照合する"},
#  "処理":["docs/design/user-personas-*.md を並べる","見出し「## 足りない要素の根拠」の直後の表を読む","行ごとに形式・根拠の語・リンク・実装済みの表示を確かめる","人物像の表の年齢を persona_ages_*.txt と照合し、外れ・不一致・行の無しを要確認にする","記号ごとに一行で出し、件数を最後に出す","要確認かリンク切れがあれば非ゼロで終わる"],
#  "引数":{"argv[0]":"設計書のフォルダ（省略時は docs/design）"},"戻り値":"終了コード（0 は全件 OK、1 は要確認かリンク切れがある）"}
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "docs/design"
AGES_DIR = Path(__file__).resolve().parent
AGE_FILES = "persona_ages_*.txt"
AGE_MIN, AGE_MAX = 10, 80
PERSONA_HEADING = "## 人物像の表"
AGE_LINE_RE = re.compile(r"^(P\d+)\s+(\d+)\s*歳?$")
AGE_CELL_RE = re.compile(r"^(\d+)歳$")
TRAILING_AGE_RE = re.compile(r"(\d+)歳$")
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


def read_table(lines, heading=HEADING):
    # {"責務":{"read_table":"指定した見出しの直後にある表の見出しと本文の行を取り出す"},
    #  "処理":["見出しの行を探す（無ければ None）","空行と見出しと表の間の説明文を飛ばし、| で始まる行を集める","表の後の文が来たら終わる","区切りの行（| ---）は除く"],
    #  "引数":{"lines":"設計書の全行のリスト","heading":"表の直前の見出し（省略時は根拠の表の見出し）"},"戻り値":"(見出し列のリスト, [(行番号, 列のリスト), ...]) または None"}
    start = None
    for index, line in enumerate(lines):
        if line.strip() == heading:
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


def load_age_map(ages_dir):
    # {"責務":{"load_age_map":"persona_ages_*.txt から、人物の番号ごとの年齢の一覧を作る"},
    #  "処理":["ages_dir の persona_ages_*.txt を名前順に読む","「P2001 38歳」の形の行から番号と年齢を取り出す","形に合わない行は読まずに飛ばす"],
    #  "引数":{"ages_dir":"persona_ages_*.txt のあるフォルダ"},"戻り値":"{番号: [年齢, ...]} の辞書"}
    ages = {}
    for path in sorted(Path(ages_dir).glob(AGE_FILES)):
        for line in path.read_text(encoding="utf-8").splitlines():
            match = AGE_LINE_RE.match(line.strip())
            if match:
                ages.setdefault(match.group(1), []).append(int(match.group(2)))
    return ages


def find_age_column(header):
    # {"責務":{"find_age_column":"表の見出しから年齢の列の位置を探す"},
    #  "処理":["「年齢」の見出しがあれば、その列を返す","無ければ「職業 年齢」のように末尾が年齢の見出しを探す（年齢は職業の欄の末尾にある）","どちらも無ければ None"],
    #  "引数":{"header":"表の見出しの列名のリスト"},
    #  "戻り値":"(列の位置, 職業の欄の末尾に年齢があるか) または None"}
    for index, name in enumerate(header):
        if name == "年齢":
            return index, False
    for index, name in enumerate(header):
        if name.endswith("年齢"):
            return index, True
    return None


def check_age_row(cells, lineno, ages_map, column):
    # {"責務":{"check_age_row":"人物像の表の一行の年齢を persona_ages_*.txt と照らし、判定を返す"},
    #  "処理":["番号の形式を確かめる","年齢の列の欄から年齢を取り出す（末尾の年齢の時は職業の欄の末尾から取る）","表の年齢が 10〜80 の範囲内か確かめる","persona_ages の行が一つだけあるか確かめる","persona_ages の年齢が範囲内で、表と一致するか確かめる"],
    #  "引数":{"cells":"表の一行の列のリスト","lineno":"設計書の行番号（番号が無い時の名前に使う）","ages_map":"load_age_map の戻り値","column":"find_age_column の戻り値（年齢の列が無い時は None）"},
    #  "戻り値":"(人物の番号, 判定（OK または要確認）, 理由の文字列)"}
    first = cells[0] if cells else ""
    label = first if re.match(r"^P\d+$", first) else f"{lineno}行目"
    if not re.match(r"^P\d+$", first):
        return label, NEEDS, f"人物の番号の形式が違う: {first}"
    if column is None:
        return label, NEEDS, "表に年齢の列が無い"
    index, combined = column
    if len(cells) <= index:
        return label, NEEDS, "年齢の欄が無い"
    cell = cells[index].strip()
    table_match = TRAILING_AGE_RE.search(cell) if combined else AGE_CELL_RE.match(cell)
    if not table_match:
        return label, NEEDS, f"年齢の欄が「NN歳」の形ではありません: {cell}"
    table_age = int(table_match.group(1))
    if not AGE_MIN <= table_age <= AGE_MAX:
        return label, NEEDS, f"年齢が 10〜80 の範囲外: {table_age}歳"
    file_ages = ages_map.get(first, [])
    if not file_ages:
        return label, NEEDS, "年齢の行が persona_ages_*.txt に無い"
    if len(file_ages) > 1:
        return label, NEEDS, "persona_ages_*.txt に同じ番号の行が複数ある"
    file_age = file_ages[0]
    if not AGE_MIN <= file_age <= AGE_MAX:
        return label, NEEDS, f"persona_ages の年齢が範囲外: {file_age}歳"
    if file_age != table_age:
        return label, NEEDS, f"年齢が一致しない（表 {table_age}歳、persona_ages {file_age}歳）"
    return label, OK, ""


def check_ages(design_dir, ages_dir=AGES_DIR):
    # {"責務":{"check_ages":"利用者像の設計書の人物像の表を走査し、年齢を persona_ages_*.txt と照合する"},
    #  "処理":["load_age_map で年齢の一覧を読む","user-personas-*.md を名前順に並べ、人物像の表を読む","行ごとに check_age_row で判定する","OK 以外を要確認の一覧にし、OK の件数を数える"],
    #  "引数":{"design_dir":"設計書のフォルダ","ages_dir":"persona_ages_*.txt のあるフォルダ"},
    #  "戻り値":"(要確認の一覧 [(番号, 判定, 理由, ファイル名)], OK の件数, 照合した人数) のタプル"}
    ages_map = load_age_map(ages_dir)
    problems, ok_count, total = [], 0, 0
    for path in sorted(Path(design_dir).glob("user-personas-*.md")):
        table = read_table(path.read_text(encoding="utf-8").splitlines(), PERSONA_HEADING)
        if table is None:
            continue
        header, rows = table
        column = find_age_column(header)
        # 年齢の行が一つも無い回（シード化より前の回）は照合の対象外とし、要確認にしない
        if not any(cells and cells[0].strip() in ages_map for _, cells in rows):
            continue
        for lineno, cells in rows:
            total += 1
            label, status, reason = check_age_row(cells, lineno, ages_map, column)
            if status == OK:
                ok_count += 1
            else:
                problems.append((label, status, reason, path.name))
    return problems, ok_count, total


def main(argv):
    # {"責務":{"main":"全件を照合して一行ずつ表示し、件数を出す"},
    #  "処理":["引数の設計書のフォルダを決める（省略時は docs/design）","check_all と check_ages の結果を記号ごとに一行で表示する","OK・要確認・リンク切れの件数を最後に表示する","年齢の照合の人数と一致数を一行で表示する","要確認かリンク切れが一件でもあれば 1 を返す"],
    #  "引数":{"argv":"コマンドライン引数（先頭が設計書のフォルダ、省略可）"},"戻り値":"終了コード（0 または 1）"}
    design_dir = Path(argv[0]) if argv else DESIGN
    results = check_all(design_dir)
    age_problems, age_ok, age_total = check_ages(design_dir)
    results.extend(age_problems)
    counts = {OK: 0, NEEDS: 0, BROKEN: 0}
    for label, status, reason, name in results:
        counts[status] += 1
        tail = f"（{reason}）" if reason else ""
        print(f"{name} {label}: {status}{tail}")
    print(f"合計 {len(results)} 件: OK {counts[OK]}、要確認 {counts[NEEDS]}、リンク切れ {counts[BROKEN]}")
    print(f"年齢の照合: {age_total} 人中、一致 {age_ok} 人（要確認は上の一覧に含む）")
    return 0 if counts[NEEDS] == 0 and counts[BROKEN] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
