# 層の連番シャードの stale 判定（U4905）。
# 設計上の判断（設計書に値が無いため仮に決める）:
#  - 目次に source_digest が無い場合は、照合できないので stale とみなす（安全側に倒す）。
#  - 目次の source_digest の型が文字列でない、または空の時は不正な目次として ValueError にする。
#  - 比較は大文字小文字を区別する完全一致とする（ダイジェストは sha256 の 16 進文字列を想定）。
#  - 目次の形式（format・version）の検査は U4905 の範囲外とし、この関数では行わない。


# {"責務":{"is_stale":"目次の source_digest と正本のダイジェストを比べ、違えば stale（True）と判定する"},
#  "処理":["目次が dict で、正本のダイジェストが空でない文字列かを検査する","目次に source_digest が無ければ stale とする","目次の値が文字列でなければ ValueError にする","両者が完全一致すれば stale でない（False）、違えば stale（True）を返す"],
#  "引数":{"manifest":"読み込んだ目次（dict）","source_digest":"現在の正本の重みのダイジェスト（文字列）"},
#  "戻り値":{"型":"bool","True":"派生シャードは古い（作り直しが必要）","False":"目次のダイジェストが正本と一致する"},
#  "副作用":{"ファイル":"なし","外部接続":"なし"},
#  "エラー":{"ValueError":"manifest が dict でない、source_digest が空でない文字列でない、目次の source_digest が文字列でない場合"}}
def is_stale(manifest, source_digest):
    if not isinstance(manifest, dict):
        raise ValueError("目次は dict である必要があります")
    if not isinstance(source_digest, str) or source_digest == "":
        raise ValueError("正本のダイジェストは空でない文字列である必要があります")
    if "source_digest" not in manifest:
        # 照合できない目次は古いものとして扱い、作り直しに回す
        return True
    recorded = manifest["source_digest"]
    if not isinstance(recorded, str):
        raise ValueError("目次の source_digest は文字列である必要があります")
    return recorded != source_digest
