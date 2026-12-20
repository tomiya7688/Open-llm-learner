# GPU 退避の計画の記録（vram_eviction_record が状態ファイルへ書いた記録列）を読み取る op（W13）。
# 読むだけで、状態ファイルは書き換えない。記録が無い時は「記録なし」を返す。
# 判断: 記録の読込みは vram_eviction_record._load_records を使い、保存の形を一つの場所で決める。
# 判断: 記録が無い（ファイルが無い・記録が空）の時は例外にせず、note に「記録なし」を入れて返す。

import vram_eviction_record
from assist_ops2 import _call_checked, _need_str

# {"責務":{"utility_eviction_read_op":"退避計画の記録の状態ファイルを読み、件数と最新の記録を返す（op: utility_eviction_read）"},
#  "処理":["state_path が空でない文字列かを検査する","vram_eviction_record._load_records で記録の列を読む（書き込みはしない）","記録の各要素が辞書かを確かめる","件数と最後の記録（最新）を返す。記録が無ければ latest を None、note を「記録なし」にする"],
#  "引数":{"req":"state_path（記録を置いた状態ファイルのパス。空でない文字列）"},
#  "戻り値":{"dict":"state_path・count（記録の件数）・latest（最後の記録の辞書か None）・note（記録がある時は「記録あり」、無い時は「記録なし」）"},
#  "副作用":"なし（状態ファイルを読むだけ。GPU・プロセス・メモリには触れない）",
#  "エラー":"state_path が文字列でない・空の時、状態ファイルの JSON が壊れている・list でない・記録が辞書でない時は trainer.InputError"}
def utility_eviction_read_op(req):
    # 要求の型を先に確かめる
    state_path = _need_str(req, "state_path").strip()
    # 読込みは記録の部品に任せ、ValueError（空の指定・JSON の誤りを含む）は入力の誤りにする
    records = _call_checked(_read_records, state_path)
    latest = records[-1] if records else None
    return {
        "state_path": state_path,
        "count": len(records),
        "latest": latest,
        "note": "記録あり" if records else "記録なし",
    }


# {"責務":{"_read_records":"記録の状態ファイルを読み、記録の列を返す（書き込みはしない）"},
#  "処理":["vram_eviction_record._load_records で列を読む","列の各要素が dict かを確かめる"],
#  "引数":{"state_path":"状態ファイルのパス"},
#  "戻り値":{"records":"記録（dict）の list。ファイルが無ければ空の list"},
#  "副作用":"なし（読むだけ）",
#  "エラー":{"ValueError":"JSON が壊れている、list でない、または記録が dict でない時"}}
def _read_records(state_path):
    # 空の指定は読まずに拒否する（カレントの直下のファイルを読まないため）
    if not state_path:
        raise ValueError("state_path は空でない文字列で指定してください")
    # 無い時は空の列、JSON が壊れている時は json の ValueError になる
    records = vram_eviction_record._load_records(state_path)
    # 記録の一つ一つが辞書であることを確かめる（壊れた記録は読まずに拒否する）
    for number, item in enumerate(records, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"記録 {number} が辞書ではありません")
    return records


# 退避計画の記録の読取り op の名前と関数の対応。serve_main は OPS の名前を許可リスト（LEARN_OPS）と照らして登録する
OPS = {
    "utility_eviction_read": utility_eviction_read_op,
}
