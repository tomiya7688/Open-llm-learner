#!/usr/bin/env python3
# 和音の記号の部品: 根音と種類から構成音を並べ、半音数だけ移調した和音の記号を返す。
# {"責務":{"module":"和音の記号（根音・種類）の構成音と移調を、標準ライブラリだけで扱う"},
#  "処理":["12音の音名を嬰記号（#）の表記で持つ","和音の種類ごとの半音の間隔を表で持つ","構成音の列と、移調後の根音・種類・表示文を返す"],
#  "引数":[],"戻り値":[],"副作用":{}}

# 12音の音名（嬰記号 # の表記に統一する。scale_notes と同じ綴り）
# {"責務":{"PITCH_NAMES":"半音の番号 0〜11 に対応する音名の一覧"},"処理":["C から B までを半音の順に並べる"],"引数":[],"戻り値":[],"副作用":{}}
PITCH_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# 音名から半音の番号（0〜11）への対応
# {"責務":{"PITCH_INDEX":"音名から半音の番号を引く表"},"処理":["PITCH_NAMES の順に番号を割り当てる"],"引数":[],"戻り値":[],"副作用":{}}
PITCH_INDEX = {name: index for index, name in enumerate(PITCH_NAMES)}

# 和音の種類と、根音からの半音の間隔
# {"責務":{"CHORD_INTERVALS":"和音の種類ごとの根音からの半音の間隔を持つ表"},"処理":["長三和音・短三和音・属七・長七・短七の間隔を定める"],"引数":[],"戻り値":[],"副作用":{}}
CHORD_INTERVALS = {
    "": (0, 4, 7),
    "m": (0, 3, 7),
    "7": (0, 4, 7, 10),
    "maj7": (0, 4, 7, 11),
    "m7": (0, 3, 7, 10),
}


# {"責務":{"_check_root":"根音の音名を検査し、半音の番号を返す"},"処理":["文字列でなければ ValueError にする","12音の表に無い音名（フラット表記を含む）は ValueError にする","半音の番号を返す"],"引数":{"root":"根音の音名（C, C#, D ... B）"},"戻り値":{"index":"半音の番号（0〜11）"},"副作用":{},"エラー":{"ValueError":"根音が文字列でない時、または表に無い音名の時"}}
def _check_root(root):
    # 文字列でない値は、音名として扱えないので拒否する
    if not isinstance(root, str):
        raise ValueError("根音は文字列で指定してください")
    # 表に無い音名（フラット表記や余分な空白を含む）は、綴りを変えずに拒否する
    if root not in PITCH_INDEX:
        raise ValueError(f"根音の音名が正しくありません: {root}")
    return PITCH_INDEX[root]


# {"責務":{"_check_quality":"和音の種類を検査する"},"処理":["文字列でなければ ValueError にする","表に無い種類は ValueError にする"],"引数":{"quality":"和音の種類（\"\", \"m\", \"7\", \"maj7\", \"m7\"）"},"戻り値":{},"副作用":{},"エラー":{"ValueError":"種類が文字列でない時、または表に無い種類の時"}}
def _check_quality(quality):
    # 文字列でない値は、種類として扱えないので拒否する
    if not isinstance(quality, str):
        raise ValueError("和音の種類は文字列で指定してください")
    if quality not in CHORD_INTERVALS:
        raise ValueError(f"和音の種類が正しくありません: {quality}")


# {"責務":{"chord_notes":"根音と種類から、和音の構成音を順に並べる"},"処理":["根音と種類を検査する","種類の間隔を根音の半音の番号に足す","12で割った余りを音名に直して並べる"],"引数":{"root":"根音の音名（C, C#, D ... B）","quality":"和音の種類（\"\", \"m\", \"7\", \"maj7\", \"m7\"）"},"戻り値":{"notes":"構成音の音名の一覧（根音から順）"},"副作用":{},"エラー":{"ValueError":"根音・種類が表に無い時"}}
def chord_notes(root, quality):
    start = _check_root(root)
    _check_quality(quality)
    # 根音から各構成音までの間隔を、12音の中の位置に直して音名にする
    return [PITCH_NAMES[(start + interval) % 12] for interval in CHORD_INTERVALS[quality]]


# {"責務":{"transpose_chord":"和音を半音数だけ移調し、移調後の根音・種類・表示文を返す"},"処理":["根音と種類を検査する","半音数を検査し、12で割った余りにする（負の数も扱う）","移調後の根音の音名と、種類をそのまま組み合わせる"],"引数":{"root":"根音の音名（C, C#, D ... B）","quality":"和音の種類（\"\", \"m\", \"7\", \"maj7\", \"m7\"）","semitones":"移調する半音数（整数。-11〜11 の範囲外は 12 で割った余りで扱う）"},"戻り値":{"root":"移調後の根音の音名","quality":"和音の種類（入力と同じ）","display":"根音と種類を続けた表示文（例: C#m7）"},"副作用":{},"エラー":{"ValueError":"根音・種類が表に無い時、または半音数が整数でない時（bool を含む）"}}
def transpose_chord(root, quality, semitones):
    start = _check_root(root)
    _check_quality(quality)
    # bool は int の一種だが、半音数としては拒否する
    if isinstance(semitones, bool) or not isinstance(semitones, int):
        raise ValueError("半音数は整数で指定してください")
    # 負の数も含め、12 で割った余りで移調先の半音の番号を求める
    new_root = PITCH_NAMES[(start + semitones) % 12]
    return {"root": new_root, "quality": quality, "display": new_root + quality}
