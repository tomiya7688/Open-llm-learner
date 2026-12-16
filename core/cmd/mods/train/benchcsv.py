# 評価の比較表の CSV 書き出し（benchcsv）。compare_benchmarks の結果を CSV の文字列に変え、指定したファイルへ一度だけ書く。
# {"責務":{"module":"比較表の結果を順位付きの CSV 文字列にし、既存のファイルを壊さずに書き出す"},
#  "処理":["結果の形（rows の配列と各行の五つの項目）を検査する","順位を 1 から付けて CSV の行にする","書き出し先の拡張子・親フォルダ・既存の有無を確かめてから書く"],
#  "引数":{"req":"result（compare_benchmarks の戻り値）・path（.csv で終わる出力先）"},
#  "戻り値":{"path":"書き出したファイルのパス","rows":"書き出した行数"},
#  "副作用":{"ファイル":"path に新しく書く（既存のファイルは上書きしない）"},
#  "エラー":"結果の形が不正・拡張子が .csv でない・親フォルダが無い・既に存在する時は trainer.InputError"}
import csv
import io
import os

import trainer

# 比較表の各行に必要な項目。欠けた行は書き出さずに拒否する。
ROW_KEYS = ("model_dir", "perplexity", "loss", "count", "dataset_sha256")
# CSV の見出し行。順位を先頭に付ける。
HEADER = ["rank"] + list(ROW_KEYS)


def check_result(result):
    # {"責務":{"check_result":"compare_benchmarks の結果の形を検査し、rows の配列を返す"},
    #  "処理":["結果が辞書で rows が配列であることを確かめる","各行が辞書で五つの項目を全て持つことを確かめる"],
    #  "引数":{"result":"compare_benchmarks の戻り値"},
    #  "戻り値":"検査を通った rows の配列",
    #  "エラー":"形が違う・項目が欠けている時は trainer.InputError"}
    if not isinstance(result, dict) or not isinstance(result.get("rows"), list):
        raise trainer.InputError("result には rows の配列を含めてください")
    rows = result["rows"]
    for i, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise trainer.InputError(f"rows の {i} 件目はオブジェクトで指定してください")
        missing = [k for k in ROW_KEYS if k not in row]
        if missing:
            raise trainer.InputError(f"rows の {i} 件目に項目が足りません: {missing}")
    return rows


def format_row(rank, row):
    # {"責務":{"format_row":"比較表の一行を、順位付きの CSV の値の並びにする"},
    #  "処理":["困惑度と損失は repr で表す（丸めない）","件数は文字列にする","文字列の列（成果物のフォルダ・文章の指紋）は None を空欄にする"],
    #  "引数":{"rank":"1 から始まる順位","row":"比較表の一行"},
    #  "戻り値":"CSV の一行分の値の並び",
    #  "エラー":"数に変換できない値は ValueError（呼び出し側で trainer.InputError に変える）"}
    return [
        rank,
        text_cell(row["model_dir"]),
        repr(float(row["perplexity"])),
        repr(float(row["loss"])),
        str(row["count"]),
        text_cell(row["dataset_sha256"]),
    ]


def text_cell(value):
    # {"責務":{"text_cell":"文字列の列の値を CSV の欄にする（None は空欄にする）"},
    #  "処理":["None なら空の文字列を返す","それ以外は str で文字列にする"],
    #  "引数":{"value":"文字列の列の値（None を含みうる）"},
    #  "戻り値":"CSV の欄に書く文字列",
    #  "副作用":"無し",
    #  "エラー":"無し"}
    # None は "None" と書くと表計算で誤読されるため、空欄にする
    if value is None:
        return ""
    return str(value)


def rows_to_csv(result):
    # {"責務":{"rows_to_csv":"比較表の結果を、見出し行と順位付きの行からなる CSV の文字列にする"},
    #  "処理":["rows を検査する","見出し行を書く","順位を 1 から付けて各行を書く（改行は \\n）"],
    #  "引数":{"result":"compare_benchmarks の戻り値"},
    #  "戻り値":"CSV の文字列（末尾も改行で終わる）",
    #  "副作用":"無し",
    #  "エラー":"形が不正な時は trainer.InputError"}
    rows = check_result(result)
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for rank, row in enumerate(rows, start=1):
        try:
            writer.writerow(format_row(rank, row))
        except (TypeError, ValueError) as e:
            raise trainer.InputError(f"rows の {rank} 件目の数値が不正です: {e}") from e
    return buf.getvalue()


def check_path(path):
    # {"責務":{"check_path":"書き出し先が .csv で、親フォルダがあり、まだ存在しないことを確かめる"},
    #  "処理":["文字列で空でないことを確かめる","拡張子が .csv であることを確かめる","親フォルダが存在するフォルダであることを確かめる","同名のファイルが無いことを確かめる"],
    #  "引数":{"path":"利用者の書き出し先"},
    #  "戻り値":"検査を通った path",
    #  "副作用":"無し（検査のみ）",
    #  "エラー":"条件を満たさない時は trainer.InputError"}
    if not isinstance(path, str) or not path:
        raise trainer.InputError("path は空でない文字列で指定してください")
    if not path.endswith(".csv"):
        raise trainer.InputError("path は .csv で終わるファイル名にしてください")
    parent = os.path.dirname(os.path.abspath(path))
    if not os.path.isdir(parent):
        raise trainer.InputError(f"親フォルダが存在しません: {parent}")
    if os.path.exists(path):
        raise trainer.InputError("同じ名前のファイルが既にあるため、上書きしません")
    return path


def write_csv(req):
    # {"責務":{"write_csv":"比較表の結果を CSV として新しいファイルに書き、書いた内容を返す"},
    #  "処理":["path を検査する","rows_to_csv で CSV の文字列を作る","排他的な新規作成（x）で utf-8 に書く"],
    #  "引数":{"req":"result（必須）と path（必須・.csv で終わる出力先）"},
    #  "戻り値":{"path":"書き出したファイルのパス","rows":"書き出した行数"},
    #  "副作用":{"ファイル":"path に新しく書く（既存のファイルは消さない）"},
    #  "エラー":"入力の誤り・既存のファイル・親フォルダが無い時は trainer.InputError"}
    if not isinstance(req, dict):
        raise trainer.InputError("要求はオブジェクトで指定してください")
    if "result" not in req:
        raise trainer.InputError("result は必須です")
    path = check_path(req.get("path"))
    text = rows_to_csv(req["result"])
    try:
        # "x" は既存のファイルがあると失敗するので、確認と書き込みの間の上書きも防ぐ
        with open(path, "x", encoding="utf-8", newline="") as f:
            f.write(text)
    except FileExistsError as e:
        raise trainer.InputError("同じ名前のファイルが既にあるため、上書きしません") from e
    return {"path": path, "rows": len(req["result"]["rows"])}
