#!/usr/bin/env python3
# nvidia-smi の CSV 出力から、GPU の空き容量（MiB）と GPU の有無を読む純粋関数。外部へは接続せず、入力の文字列だけを読む。
# {"責務":{"module":"nvidia-smi の出力（memory.free の CSV）を読み、空き MiB と GPU の有無を返す。読めない出力は None と False にする"},
#  "処理":["空行と見出しの行（数字で始まらない行）を飛ばす","各行の先頭の欄を整数として読む","読めた値のうち最大を空き容量とする"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","外部":"なし"}}

import re

# 数字だけの欄（先頭の欄）を読む。単位の文字（MiB など）や空白は前後に許す。
_NUMBER_RE = re.compile(r"^\s*(\d+)(?:\s*(?:MiB|MB)?)?\s*$", re.IGNORECASE)


def _numbers(smi_output):
    # {"責務":{"_numbers":"nvidia-smi の出力から、読めた空き MiB の一覧を取り出す"},
    #  "処理":["None と空の文字列は空の一覧にする","行ごとに先頭の欄（カンマ区切り）を取る","数字だけの欄を整数にする。見出し・不正な行は飛ばす"],
    #  "引数":{"smi_output":"nvidia-smi の出力（文字列または None）"},
    #  "戻り値":"読めた空き MiB（整数）のリスト。読めなければ空のリスト",
    #  "副作用":{"ファイル":"なし","外部":"なし"}}
    if not isinstance(smi_output, str) or not smi_output.strip():
        return []
    values = []
    for raw in smi_output.splitlines():
        line = raw.strip()
        if not line:
            continue
        # 先頭の欄だけを使う。複数の欄がある出力でも、空き容量は先頭に置かれる前提。
        first = line.split(",")[0]
        match = _NUMBER_RE.match(first)
        if match:
            values.append(int(match.group(1)))
    return values


# {"責務":{"read_free_vram_mb":"nvidia-smi の CSV 出力から空き VRAM（MiB）を整数で返す。読めない時は None"},
#  "処理":["数字の行を集める","行が無ければ None を返す","複数の GPU がある時は一番大きい空き容量を返す"],
#  "引数":{"smi_output":"nvidia-smi --query-gpu=memory.free --format=csv の出力（見出しの行があっても良い）"},
#  "戻り値":"空き MiB（0 以上の整数）または None（空・不正な出力の時）",
#  "副作用":{"ファイル":"なし","外部":"なし"},
#  "補足":"例外は投げない。見出しの「memory.free [MiB]」は数字でないので飛ばす"}
def read_free_vram_mb(smi_output):
    values = _numbers(smi_output)
    if not values:
        return None
    return max(values)


# {"責務":{"gpu_present":"nvidia-smi の出力に GPU が一つ以上あるかを返す"},
#  "処理":["数字の行を集める","一つでもあれば True にする"],
#  "引数":{"smi_output":"nvidia-smi の出力（文字列または None）"},
#  "戻り値":"GPU が読めれば True、空・不正・None なら False",
#  "副作用":{"ファイル":"なし","外部":"なし"}}
def gpu_present(smi_output):
    return len(_numbers(smi_output)) > 0
