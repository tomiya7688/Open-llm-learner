# 補助機能の三つ（発言の区間化・片手向けの配置・注釈の配置）を、学習の要求の op として呼べるようにする入口（U2804）。
# {"責務":{"module":"三つの純粋関数（speaker_turns・one_hand_layout・annotation_layout）を、要求の辞書から呼べる op にまとめる。学習の状態や資源には触れない",
#  "処理":["要求の型を検査する","部品の関数に渡し、結果を辞書にして返す","部品の ValueError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"各 op の要求の辞書（op ごとの形は各関数の説明を参照）"},
#  "戻り値":{"各 op":"結果の辞書（utility_speaker_turns は turns、utility_one_hand_order は names、utility_annotation_layout は placed）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import speaker_turns
import one_hand_layout
import annotation_layout
import trainer


# {"責務":{"_need_list":"要求の項目が列（list）かを検査する"},
#  "処理":["項目の値が list かを確かめる"],
#  "引数":{"req":"要求の辞書","key":"項目の名前"},
#  "戻り値":"検査を通った list",
#  "副作用":"なし",
#  "エラー":"list でない時は trainer.InputError"}
def _need_list(req, key):
    value = req.get(key)
    if not isinstance(value, list):
        raise trainer.InputError(f"{key} は列で指定してください")
    return value


# {"責務":{"_need_number":"要求の項目が数（真偽値を除く）かを検査する"},
#  "処理":["項目の値が int か float で、bool でないかを確かめる"],
#  "引数":{"req":"要求の辞書","key":"項目の名前"},
#  "戻り値":"検査を通った数",
#  "副作用":"なし",
#  "エラー":"数でない時は trainer.InputError"}
def _need_number(req, key):
    value = req.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise trainer.InputError(f"{key} は数で指定してください")
    return value


# {"責務":{"_need_str":"要求の項目が文字列かを検査する"},
#  "処理":["項目の値が str かを確かめる"],
#  "引数":{"req":"要求の辞書","key":"項目の名前"},
#  "戻り値":"検査を通った文字列",
#  "副作用":"なし",
#  "エラー":"文字列でない時は trainer.InputError"}
def _need_str(req, key):
    value = req.get(key)
    if not isinstance(value, str):
        raise trainer.InputError(f"{key} は文字列で指定してください")
    return value


# {"責務":{"_call":"部品の関数を呼び、ValueError を trainer.InputError に言い換える"},
#  "処理":["関数を引数つきで呼ぶ","ValueError は同じ文言の trainer.InputError にして送出する"],
#  "引数":{"func":"呼ぶ部品の関数","args":"関数に渡す引数"},
#  "戻り値":"関数の戻り値",
#  "副作用":"部品の副作用に従う（この関数自身は何もしない）",
#  "エラー":"ValueError を trainer.InputError に言い換える"}
def _call(func, *args):
    try:
        return func(*args)
    except trainer.InputError:
        raise
    except ValueError as exc:
        raise trainer.InputError(str(exc))


# {"責務":{"utility_speaker_turns_op":"発言の列を、同じ話者が続く区間の列にまとめる（op: utility_speaker_turns）"},
#  "処理":["utterances が列かを検査する","speaker_turns.merge_speaker_turns に渡す"],
#  "引数":{"req":"utterances（{speaker, start, text} の列）"},
#  "戻り値":{"turns":"区間の列 [{speaker, start, end, text}]"},
#  "副作用":"なし",
#  "エラー":"列でない・発言の形や秒の誤り・昇順でない時は trainer.InputError"}
def utility_speaker_turns_op(req):
    utterances = _need_list(req, "utterances")
    return {"turns": _call(speaker_turns.merge_speaker_turns, utterances)}


# {"責務":{"utility_one_hand_order_op":"操作の一覧と利き手から、片手で届きやすい順の名前の列を返す（op: utility_one_hand_order）"},
#  "処理":["actions が列かを検査する","handedness が文字列かを検査する","one_hand_layout.order_one_hand_actions に渡す"],
#  "引数":{"req":"actions（{name, priority} の列）と handedness（right または left）"},
#  "戻り値":{"names":"優先度の高い順の名前の列（left の時は反転した順）"},
#  "副作用":"なし",
#  "エラー":"列でない・利き手の誤り・name や priority の誤りは trainer.InputError"}
def utility_one_hand_order_op(req):
    actions = _need_list(req, "actions")
    handedness = _need_str(req, "handedness")
    return {"names": _call(one_hand_layout.order_one_hand_actions, actions, handedness)}


# {"責務":{"utility_annotation_layout_op":"画面の幅・高さと注釈の列から、重ならない注釈の枠の位置を返す（op: utility_annotation_layout）"},
#  "処理":["width と height が数かを検査する","annotations が列かを検査する","annotation_layout.layout_annotations に渡す"],
#  "引数":{"req":"width・height（正の数）と annotations（{id, x, y, w, h} の列）"},
#  "戻り値":{"placed":"注釈の列 [{id, x, y, placed}]（入力の順）"},
#  "副作用":"なし",
#  "エラー":"数でない・列でない・画面の大きさや注釈の値の誤りは trainer.InputError"}
def utility_annotation_layout_op(req):
    width = _need_number(req, "width")
    height = _need_number(req, "height")
    annotations = _need_list(req, "annotations")
    return {"placed": _call(annotation_layout.layout_annotations, width, height, annotations)}


# 学習の要求の op の登録（名前 → 関数）。serve_main が trainer.OPS に setdefault で足す。
OPS = {
    "utility_speaker_turns": utility_speaker_turns_op,
    "utility_one_hand_order": utility_one_hand_order_op,
    "utility_annotation_layout": utility_annotation_layout_op,
}
