#!/usr/bin/env python3
# 学習画面の LEARN_OPS のうち、利用者画面（utility_panel.js・index.html）に出ていない op を分類して出力する。
# 出力: 接頭辞ごとの件数と、op・接頭辞の TSV。gui/ や core/ は変更しない（読むだけ）。
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SERVE_MAIN = REPO / "core" / "cmd" / "mods" / "train" / "serve_main.py"
SCREEN_FILES = [REPO / "gui" / "learn" / "utility_panel.js", REPO / "gui" / "learn" / "index.html"]

# 文字列リテラルだけの LEARN_OPS タプルを捕まえる正規表現（後ろのコメントは含めない）
TUPLE_RE = re.compile(r'LEARN_OPS\s*=\s*\(((?:\s*"[^"\n]*"\s*,?)*)\s*\)')
ITEM_RE = re.compile(r'"([^"\n]*)"')


# {
#   "責務": "serve_main.py の LEARN_OPS タプルから op 名の一覧を取り出す",
#   "処理": "文字列リテラルだけのタプルを正規表現で探し、各要素を順番に取り出す",
#   "引数": {"src": "serve_main.py のソース全文（str）"},
#   "戻り値": "op 名のリスト（出現順、重複はそのまま）",
#   "副作用": "なし",
#   "エラー": "LEARN_OPS が見つからない時は ValueError",
#   "補足": "コメント内の括弧や引用符に影響されないよう、タプルの中身は文字列リテラルに限定している"
# }
def parse_learn_ops(src):
    m = TUPLE_RE.search(src)
    if m is None:
        raise ValueError("LEARN_OPS のタプルが見つかりません")
    return ITEM_RE.findall(m.group(1))


# {
#   "責務": "op 名から接頭辞を求める",
#   "処理": "utility_ で始まる時は、その後ろの最初のアンダースコアまでを接頭辞にする。それ以外は other",
#   "引数": {"op": "op 名（str）"},
#   "戻り値": "接頭辞（例: utility_model_card は model、utility_unit は unit）。対象外は other",
#   "副作用": "なし",
#   "エラー": "なし",
#   "補足": "utility_ だけで後ろが空の時は other とする"
# }
def prefix_of(op):
    if not op.startswith("utility_"):
        return "other"
    rest = op[len("utility_"):]
    head = rest.split("_", 1)[0]
    return head if head else "other"


# {
#   "責務": "画面ファイルに出ていない op を残す",
#   "処理": "各 op を引用符で囲んだ形で画面ファイルの本文から探し、一つも見つからない op だけを残す",
#   "引数": {"ops": "op 名のリスト", "screen_texts": "画面ファイルの本文のリスト（str）"},
#   "戻り値": "未確認（画面に無い）op のリスト（入力の順番を保つ）",
#   "副作用": "なし",
#   "エラー": "なし",
#   "補足": "引用符で囲んで探すので utility_unit が utility_unit_x に誤って一致しない"
# }
def subtract_screened(ops, screen_texts):
    # 引用符付きで一致する op を画面側から除く
    joined = "\n".join(screen_texts)
    return [op for op in ops if re.search(r'["\']' + re.escape(op) + r'["\']', joined) is None]


# {
#   "責務": "未確認 op の接頭辞ごとの件数を数える",
#   "処理": "各 op の接頭辞を求めて件数を集計し、件数の多い順に並べる",
#   "引数": {"ops": "未確認 op のリスト"},
#   "戻り値": "(接頭辞, 件数) のリスト（件数の降順、同数は接頭辞の昇順）",
#   "副作用": "なし",
#   "エラー": "なし",
#   "補足": "件数の合計は入力の件数と一致する"
# }
def count_by_prefix(ops):
    counter = Counter(prefix_of(op) for op in ops)
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))


# {
#   "責務": "分類結果を文書向けのテキストにする",
#   "処理": "件数の要約と、op・接頭辞の TSV を組み立てる",
#   "引数": {"ops": "未確認 op のリスト"},
#   "戻り値": "標準出力に出す文字列",
#   "副作用": "なし",
#   "エラー": "なし",
#   "補足": "先頭に総数を置き、TSV の列見出しは op と prefix"
# }
def render(ops):
    lines = [f"total_unscreened\t{len(ops)}", "prefix\tcount"]
    lines += [f"{prefix}\t{n}" for prefix, n in count_by_prefix(ops)]
    lines += ["", "op\tprefix"]
    lines += [f"{op}\t{prefix_of(op)}" for op in ops]
    return "\n".join(lines) + "\n"


# {
#   "責務": "スクリプトの入口。ファイルを読み、分類結果を標準出力に出す",
#   "処理": "serve_main.py から op を読み、画面ファイルで差し引き、render の結果を出す",
#   "引数": {"argv": "未使用（将来の拡張用）"},
#   "戻り値": "終了コード（0: 正常）",
#   "副作用": "標準出力へ書く。ファイルは読むだけ",
#   "エラー": "ファイルが無い時は OSError、タプルが無い時は ValueError を送出する",
#   "補足": "head で途中で切られた時（BrokenPipe）は静かに 0 で終える"
# }
def main(argv=None):
    ops = parse_learn_ops(SERVE_MAIN.read_text(encoding="utf-8"))
    screen_texts = [p.read_text(encoding="utf-8") for p in SCREEN_FILES]
    try:
        sys.stdout.write(render(subtract_screened(ops, screen_texts)))
    except BrokenPipeError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
