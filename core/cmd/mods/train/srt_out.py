#!/usr/bin/env python3
# 字幕の書き出し（SRT）: 区間（開始・終了・本文）の一覧を SRT の書式の文字列にする。標準ライブラリだけを使う。
# {"責務":{"srt_out":"字幕の区間を SRT の文字列へ変換し、不正な区間を拒否する"},
#  "処理":["各区間の時刻と本文を検査する","時刻をミリ秒に丸めて hh:mm:ss,mmm の書式にする","番号・時刻・本文・空行の順に並べる"],
#  "引数":{},"戻り値":{"to_srt":"SRT の文字列"},"副作用":{}}

import math


def _to_ms(seconds, label):
    # {"責務":{"_to_ms":"秒の値を検査し、ミリ秒の整数にする"},"処理":["数値（bool 以外）か、有限か、負でないかを検査する","ミリ秒へ四捨五入する"],"引数":{"seconds":"秒の値","label":"エラー文に出す名前（start・end）"},"戻り値":{"_to_ms":"ミリ秒の整数"},"副作用":{},"エラー":{"ValueError":"数値でない・有限でない・負の時"}}
    # 真偽値は数値として扱わない（True を 1 秒にしない）
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise ValueError(f"{label} は数値で指定してください: {seconds!r}")
    if not math.isfinite(seconds):
        raise ValueError(f"{label} は有限の数値で指定してください: {seconds!r}")
    if seconds < 0:
        raise ValueError(f"{label} に負の時刻は使えません: {seconds!r}")
    return int(round(seconds * 1000))


def _format_time(ms):
    # {"責務":{"_format_time":"ミリ秒を SRT の時刻 hh:mm:ss,mmm にする"},"処理":["時・分・秒・ミリ秒に分ける","0 埋めして並べる"],"引数":{"ms":"ミリ秒の整数"},"戻り値":{"_format_time":"hh:mm:ss,mmm の文字列"},"副作用":{}}
    hours, rest = divmod(ms, 3600000)
    minutes, rest = divmod(rest, 60000)
    secs, millis = divmod(rest, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def _check_cue(cue, index):
    # {"責務":{"_check_cue":"一つの区間の形と中身を検査し、時刻をミリ秒で返す"},"処理":["start・end・text の有無を確かめる","時刻の値と順序を検査する","本文が空でないことを確かめる"],"引数":{"cue":"{start, end, text} の辞書","index":"エラー文に出す区間の番号（1 から）"},"戻り値":{"_check_cue":"(開始のミリ秒, 終了のミリ秒, 本文) の組"},"副作用":{},"エラー":{"ValueError":"鍵が無い・時刻が不正・終了が開始より前・本文が空の時"}}
    if not isinstance(cue, dict):
        raise ValueError(f"区間 {index} は辞書で指定してください")
    for key in ("start", "end", "text"):
        if key not in cue:
            raise ValueError(f"区間 {index} に {key} がありません")
    start_ms = _to_ms(cue["start"], f"区間 {index} の start")
    end_ms = _to_ms(cue["end"], f"区間 {index} の end")
    if end_ms < start_ms:
        raise ValueError(f"区間 {index} の終了が開始より前です")
    text = cue["text"]
    if not isinstance(text, str) or text.strip() == "":
        raise ValueError(f"区間 {index} の本文が空です")
    return start_ms, end_ms, text


def to_srt(cues):
    # {"責務":{"to_srt":"字幕の区間の一覧を SRT の文字列にする"},"処理":["各区間を検査して時刻を整える","番号・時刻・本文の順に一区間ずつ組む","区間どうしを空行で区切る"],"引数":{"cues":"{start, end, text} の一覧（秒）"},"戻り値":{"to_srt":"SRT の文字列。区間が無い時は空の文字列"},"副作用":{},"エラー":{"ValueError":"不正な区間がある時"},"補足":"番号は 1 から振る。各区間は番号・時刻・本文の行と、末尾の空行で構成する"}
    blocks = []
    for index, cue in enumerate(cues, start=1):
        # 区間を検査してから、番号・時刻・本文の行を組む
        start_ms, end_ms, text = _check_cue(cue, index)
        blocks.append(
            f"{index}\n{_format_time(start_ms)} --> {_format_time(end_ms)}\n{text}\n"
        )
    # 区間の間は空行で区切る（一覧が空なら空の文字列）
    return "\n".join(blocks)
