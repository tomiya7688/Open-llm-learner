#!/usr/bin/env python3
# サブエージェントの呼び出し割合を見る（U970）。HEAD から遡って Implemented-By の記録を数え、sonnet・opus の割合が目安を超えたら exit 1 にする。
# {"責務":{"main":"直近の Implemented-By 付きコミットのモデル割合を出し、目安を超えたら NG にする"},
#  "処理":["git log で HEAD から全コミット本文を読む","Implemented-By を持つコミットを新しい順に --last 件まで数える","haiku・sonnet・opus 以外や model= が無いものは「不明」として数える","割合を出して目安と比べ、次の委任の既定を一行で出す"],
#  "引数":{"--last":"数えるコミット数（既定 40）","--target-sonnet":"sonnet の目安の割合（既定 0.25）","--target-opus":"opus の目安の割合（既定 0.0）"},
#  "戻り値":{"exit 0":"記録なし、または目安の内","exit 1":"sonnet か opus が目安を超えた","exit 2":"git の読み取りに失敗した"},
#  "副作用":{"標準出力":"割合と判定を一行ずつ出す","ネットワーク":"なし（git の読み取りのみ）"}}
import argparse
import re
import subprocess
import sys

MODELS = ("haiku", "sonnet", "opus")
UNKNOWN = "不明"
RECORD_SEP = "\x1e"
TRAILER = re.compile(r"^Implemented-By:(.*)$", re.MULTILINE)
MODEL_FIELD = re.compile(r"model=(\S+)")


# {"責務":{"git_messages":"HEAD から遡った全コミットの本文を、新しい順の一覧で返す"},"処理":["コミット本文を区切り記号付きで一度に読む","区切り記号で分けて一覧にする"],"引数":{},"戻り値":{"messages":"コミット本文の一覧（新しい順）"},"副作用":"git log を一度実行する"}
def git_messages():
    # git の読み取りだけを行い、コミット本文を新しい順に返す。
    out = subprocess.run(
        ["git", "log", f"--format=%B{RECORD_SEP}", "HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout
    return [m.strip() for m in out.split(RECORD_SEP) if m.strip()]


# {"責務":{"model_of":"一つのコミット本文から、Implemented-By の記録のモデル名を取り出す"},"処理":["Implemented-By 行が無ければ None を返す","model= の値が haiku・sonnet・opus のどれかならその名前を返す","それ以外（model= が無い、許可外の名前）は不明にする"],"引数":{"message":"コミット本文"},"戻り値":{"label":"haiku・sonnet・opus・不明 のいずれか。記録が無ければ None"},"副作用":"なし"}
def model_of(message):
    # 最初の Implemented-By 行を見て、モデル名を一つに決める。
    found = TRAILER.search(message)
    if not found:
        return None
    field = MODEL_FIELD.search(found.group(1))
    if field and field.group(1) in MODELS:
        return field.group(1)
    return UNKNOWN


# {"責務":{"collect_models":"新しい順のコミット本文から、Implemented-By を持つものを last 件まで数える"},"処理":["本文を新しい順に見る","Implemented-By の記録が無いコミットは飛ばす","記録があるコミットのモデル名を一覧に足す","last 件に達したら止める"],"引数":{"messages":"コミット本文の一覧（新しい順）","last":"数える件数"},"戻り値":{"labels":"モデル名（haiku・sonnet・opus・不明）の一覧"},"副作用":"なし"}
def collect_models(messages, last):
    # 記録のあるコミットだけを last 件まで集める。記録の無いコミットは件数に入れない。
    labels = []
    for message in messages:
        if len(labels) >= last:
            break
        label = model_of(message)
        if label is not None:
            labels.append(label)
    return labels


# {"責務":{"tally":"モデル名の一覧から、各名前の件数と合計を数える"},"処理":["haiku・sonnet・opus・不明 の件数を 0 で用意する","一覧を一件ずつ数える","合計を件数の和にする"],"引数":{"labels":"モデル名の一覧"},"戻り値":{"counts":"名前ごとの件数の辞書（合計も含む）"},"副作用":"なし"}
def tally(labels):
    # 4 つの名前の件数を数え、合計を付けて返す。
    counts = {name: 0 for name in (*MODELS, UNKNOWN)}
    for label in labels:
        counts[label] += 1
    counts["合計"] = len(labels)
    return counts


# {"責務":{"ratio":"件数を合計で割って割合にする"},"処理":["合計が 0 なら 0.0 を返す","件数を合計で割る"],"引数":{"count":"件数","total":"合計"},"戻り値":{"ratio":"0.0 から 1.0 の割合"},"副作用":"なし"}
def ratio(count, total):
    # 合計が 0 の時は割り算をせず 0.0 にする。
    if total == 0:
        return 0.0
    return count / total


# {"責務":{"is_over":"sonnet または opus の割合が目安を超えたかを判定する"},"処理":["sonnet の割合と目安を比べる","opus の割合と目安を比べる","どちらかが超えていれば True にする"],"引数":{"counts":"tally が返した件数の辞書","target_sonnet":"sonnet の目安","target_opus":"opus の目安"},"戻り値":{"over":"超えていれば True"},"副作用":"なし"}
def is_over(counts, target_sonnet, target_opus):
    # 目安ちょうどは超えていないとして扱う。
    total = counts["合計"]
    return ratio(counts["sonnet"], total) > target_sonnet or ratio(counts["opus"], total) > target_opus


# {"責務":{"report_lines":"件数と判定から、出力する一行ずつの文を作る"},"処理":["合計が 0 なら「記録なし」だけを返す","モデル別の件数と割合の行を作る","目安内か超過かの判定行を作る","最後に次の委任の既定の行を付ける"],"引数":{"counts":"tally の結果","target_sonnet":"sonnet の目安","target_opus":"opus の目安"},"戻り値":{"lines":"出力する行の一覧","over":"目安を超えたかどうか"},"副作用":"なし"}
def report_lines(counts, target_sonnet, target_opus):
    # 出力の文面をまとめて作る。標準出力への書き出しは main が行う。
    total = counts["合計"]
    if total == 0:
        return ["記録なし"], False
    lines = [f"対象: 直近 {total} 件の Implemented-By 付きコミット"]
    for name in (*MODELS, UNKNOWN):
        lines.append(f"{name}: {counts[name]} 件 ({ratio(counts[name], total) * 100:.1f}%)")
    over = is_over(counts, target_sonnet, target_opus)
    if over:
        lines.append(
            f"判定: 目安超過（sonnet 目安 {target_sonnet * 100:.1f}%、opus 目安 {target_opus * 100:.1f}%）"
        )
        lines.append("次の委任は haiku。sonnet は作業表の行に判断の印がある時だけ")
        lines.append("次の委任の既定: haiku（判断が要る行だけ sonnet）")
    else:
        lines.append(
            f"判定: 目安内（sonnet 目安 {target_sonnet * 100:.1f}%、opus 目安 {target_opus * 100:.1f}%）"
        )
        lines.append("次の委任の既定: haiku")
    return lines, over


# {"責務":{"parse_args":"コマンドライン引数を読み、既定の値を補う"},"処理":["--last・--target-sonnet・--target-opus を定義する","既定は 40・0.25・0.0 にする","引数を解析して結果を返す"],"引数":{"argv":"引数の一覧（None なら標準の引数）"},"戻り値":{"args":"解析済みの引数"},"副作用":"なし"}
def parse_args(argv=None):
    # 既定値を持つ引数を作る。割合は 0 から 1 の数で受け取る。
    parser = argparse.ArgumentParser(description="サブエージェントの呼び出し割合を見る")
    parser.add_argument("--last", type=int, default=40, help="数える Implemented-By 付きコミット数（既定 40）")
    parser.add_argument("--target-sonnet", type=float, default=0.25, help="sonnet の目安の割合（既定 0.25）")
    parser.add_argument("--target-opus", type=float, default=0.0, help="opus の目安の割合（既定 0.0）")
    return parser.parse_args(argv)


# {"責務":{"main":"引数を読み、git の記録から割合を出して判定の行を表示する"},"処理":["引数を解析する","git の本文を読む（失敗なら exit 2）","モデル名を数えて報告の行を出す","超過なら exit 1、目安内なら exit 0 を返す"],"引数":{"argv":"引数の一覧（None なら標準の引数）"},"戻り値":{"code":"終了コード（0・1・2）"},"副作用":{"標準出力":"報告の行を一行ずつ出す","標準エラー":"git の読み取りに失敗した時だけ"}}
def main(argv=None):
    # 読み取りの失敗は exit 2 にして、判定の結果と区別する。
    args = parse_args(argv)
    try:
        messages = git_messages()
    except (OSError, subprocess.CalledProcessError):
        print("git の読み取りに失敗しました", file=sys.stderr)
        return 2
    counts = tally(collect_models(messages, args.last))
    lines, over = report_lines(counts, args.target_sonnet, args.target_opus)
    for line in lines:
        print(line)
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
