# 呼び出し側が渡した「話者・開始秒・本文」の発言の列から、同じ話者が続く区間を作る（U2801）。
# 音声認識や話者の判定は行わない。入力の検査と区間へのまとめだけを担当する。
# {"責務":{"module":"発言の列を検査し、同じ話者が続く発言を一つの区間にまとめる"},
#  "処理":["入力の型と秒の値を検査する","開始秒の昇順を検査する","同じ話者が続く発言を一区間にまとめ、本文を改行で連結する","区間の終了を次の区間の開始、最後の区間は最後の発言の秒にする"],
#  "引数":{},"戻り値":{},"副作用":{},"エラー":{"例外":"ValueError（入力が仕様に合わない時）"}}

import math


# {"責務":{"merge_speaker_turns":"発言の列を、同じ話者が続く区間の列にまとめる"},
#  "処理":["空の列なら空の列を返す","各発言を検査し、昇順を確かめる","同じ話者が続く発言を一区間にまとめる","区間の終了を次の区間の開始、最後は最後の発言の秒にする"],
#  "引数":{"utterances":"発言の列。各発言は {\"speaker\": 空でない文字列, \"start\": 0以上の有限の数, \"text\": 文字列} の dict"},
#  "戻り値":{"型":"list[dict]","内容":"区間の列。各区間は {\"speaker\", \"start\", \"end\", \"text\"}"},
#  "副作用":{},
#  "エラー":{"例外":"ValueError（話者が空、秒が負・NaN・無限大、昇順でない、発言が dict でない、本文が文字列でない）"}}
def merge_speaker_turns(utterances):
    # 空の入力は空の列として返す
    if not utterances:
        return []

    # 検査済みの発言を、入力の順のまま保持する
    checked = []
    previous_start = None
    for index, item in enumerate(utterances):
        speaker, start, text = _check_utterance(item, index)
        # 開始秒は昇順（同じ秒は許可）でなければならない
        if previous_start is not None and start < previous_start:
            raise ValueError(f"発言 {index} の開始秒が前の発言より小さいです")
        previous_start = start
        checked.append((speaker, start, text))

    # 同じ話者が続く発言を一区間にまとめる
    turns = []
    for speaker, start, text in checked:
        if turns and turns[-1]["speaker"] == speaker:
            # 直前の区間と同じ話者なので、本文を改行で連結する
            turns[-1]["texts"].append(text)
        else:
            turns.append({"speaker": speaker, "start": start, "texts": [text]})

    # 区間の終了は次の区間の開始、最後の区間は最後の発言の秒にする
    last_start = checked[-1][1]
    result = []
    for position, turn in enumerate(turns):
        if position + 1 < len(turns):
            end = turns[position + 1]["start"]
        else:
            end = last_start
        result.append({
            "speaker": turn["speaker"],
            "start": turn["start"],
            "end": end,
            "text": "\n".join(turn["texts"]),
        })
    return result


# {"責務":{"_check_utterance":"一つの発言を検査し、話者・開始秒・本文を取り出す"},
#  "処理":["発言が dict か確かめる","話者が空でない文字列か確かめる","開始秒が bool でない有限の 0 以上の数か確かめる","本文が文字列か確かめる"],
#  "引数":{"item":"検査する発言","index":"発言の位置（エラー表示用）"},
#  "戻り値":{"型":"tuple","内容":"(話者, 開始秒, 本文)"},
#  "副作用":{},
#  "エラー":{"例外":"ValueError（検査に合わない時）"}}
def _check_utterance(item, index):
    # 発言が dict でなければ拒否する
    if not isinstance(item, dict):
        raise ValueError(f"発言 {index} が辞書ではありません")

    speaker = item.get("speaker")
    if not isinstance(speaker, str) or speaker.strip() == "":
        raise ValueError(f"発言 {index} の話者が空または文字列ではありません")

    # bool は int の一種なので、数として扱わないよう先に除外する
    start = item.get("start")
    if isinstance(start, bool) or not isinstance(start, (int, float)):
        raise ValueError(f"発言 {index} の開始秒が数ではありません")
    if not math.isfinite(start):
        raise ValueError(f"発言 {index} の開始秒が有限の数ではありません")
    if start < 0:
        raise ValueError(f"発言 {index} の開始秒が負です")

    text = item.get("text")
    if not isinstance(text, str):
        raise ValueError(f"発言 {index} の本文が文字列ではありません")

    return speaker, start, text
