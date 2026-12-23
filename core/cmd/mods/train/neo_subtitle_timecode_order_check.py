# 字幕（SRT 形式）の cue の開始・終了時刻が正しい形で、順番どおりかを確かめる。
# {"責務":{"module":"cue の一覧について、時刻の形式・start < end・前の cue の終了以降に始まること を確かめ、問題の一覧を dict で返す"},
#  "処理":["時刻の形式（HH:MM:SS,mmm）を正規表現で確かめ、ミリ秒に換算する関数を持つ","cue の一覧を先頭から順に調べる","不正な入力は例外にせず、問題の説明として一覧に入れる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"neo_subtitle_timecode_order_check 関数と内部の変換関数を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"例外":"なし。入力の不正は problems に入れて返す"}}
import re
from typing import Optional

# SRT の時刻形式 "HH:MM:SS,mmm" に完全一致する正規表現（時は 2 桁、分・秒は 00〜59、ミリ秒は 3 桁）
_TIMECODE_RE = re.compile(r"([0-9]{2}):([0-5][0-9]):([0-5][0-9]),([0-9]{3})")


# {"責務":"時刻の文字列を、ミリ秒の整数に変換する","処理":["形式（HH:MM:SS,mmm）に完全一致するか確かめる","一致すれば時・分・秒・ミリ秒をミリ秒に換算する","一致しなければ None を返す"],"引数":{"text":"時刻の文字列"},"戻り値":{"型":"int または None","内容":"ミリ秒。形式が合わない時は None"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"なし"},"補足":{"完全一致":"fullmatch を使い、末尾の改行なども不正として扱う"}}
def _parse_timecode(text: str) -> Optional[int]:
    # 形式に完全一致しなければ不正として None を返す
    match = _TIMECODE_RE.fullmatch(text)
    if match is None:
        return None
    # 時・分・秒・ミリ秒の順に整数へ変換する
    hours, minutes, seconds, millis = (int(part) for part in match.groups())
    # 全体をミリ秒に換算する
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis


# {"責務":"cue の一覧について、開始・終了の形式、start < end、前の cue の終了以降に始まることを確かめる","処理":["一覧でなければ、その旨の問題を一件返す","各 cue が dict か、start と end が文字列かを確かめる","各時刻の形式を確かめ、不正なら問題に入れる","start が end 未満か確かめる","直前の cue の終了より前に始まっていないか確かめる","前の cue の情報が分からない時（不正な cue の後）は比較しない"],"引数":{"cues":"cue の一覧。各 cue は start と end を持つ dict（時刻は HH:MM:SS,mmm の文字列）"},"戻り値":{"型":"dict","内容":"ok（問題が無い時 True）と problems（cue の番号付きの問題の説明の一覧）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"なし。形式や型の不正は problems に入れる"},"補足":{"空の一覧":"問題が無いので ok は True になる","番号":"問題の説明には 0 から始まる cue の番号を付ける"}}
def neo_subtitle_timecode_order_check(cues: list) -> dict:
    # 一覧でなければ、問題を一件だけ返す
    if not isinstance(cues, list):
        return {"ok": False, "problems": ["cues は list にしてください"]}

    # 問題の説明を順に集める
    problems = []
    # 直前の cue の終了時刻（ミリ秒）。比較できない時は None
    prev_end_ms = None
    for index, cue in enumerate(cues):
        # cue が dict でなければ問題にして、比較を打ち切る
        if not isinstance(cue, dict):
            problems.append("cue %d: dict ではありません" % index)
            prev_end_ms = None
            continue

        start_text = cue.get("start")
        end_text = cue.get("end")
        # start と end が文字列でなければ問題にして、比較を打ち切る
        if not isinstance(start_text, str) or not isinstance(end_text, str):
            problems.append("cue %d: start と end は文字列にしてください" % index)
            prev_end_ms = None
            continue

        start_ms = _parse_timecode(start_text)
        end_ms = _parse_timecode(end_text)
        # 形式が不正な時刻は、どちらも問題として残す
        if start_ms is None:
            problems.append("cue %d: start の形式が不正です（HH:MM:SS,mmm）" % index)
        if end_ms is None:
            problems.append("cue %d: end の形式が不正です（HH:MM:SS,mmm）" % index)
        if start_ms is None or end_ms is None:
            prev_end_ms = None
            continue

        # start は end より前でなければならない
        if start_ms >= end_ms:
            problems.append("cue %d: start が end 以上です" % index)
        # 直前の cue の終了より前に始まっていないか確かめる
        if prev_end_ms is not None and start_ms < prev_end_ms:
            problems.append("cue %d: 前の cue の終了より前に始まっています" % index)
        prev_end_ms = end_ms

    # 問題が一件も無ければ ok は True
    return {"ok": len(problems) == 0, "problems": problems}
