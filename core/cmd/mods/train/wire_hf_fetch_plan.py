"""Hugging Face の取得計画（repo・filename・保存先・revision）を検査して返す、薄い配線モジュール。

通信もファイル操作も行わない。取得の実行は hf_model_fetch.fetch_file に任せ、
ここでは取得計画の形（dict・必須キー・空文字）の検査と、計画の組み立てだけを行う。
標準ライブラリのみに依存する。
"""


# 配線された処理の識別名。
OP_NAME = "utility_hf_fetch_plan_op"

# 必須のキー。欠けていれば ValueError にする。
_REQUIRED_KEYS = ("repo", "filename", "dest_dir")

# revision が省かれた時の既定値（hf_model_fetch.fetch_file の既定と同じ）。
_DEFAULT_REVISION = "main"


# _require_text
# {
#   "責務": "必須の文字列値が、空でない str であることを確かめる。",
#   "処理": "値が str か確認し、空文字（空白だけを含む場合も含む）なら ValueError にする。",
#   "引数": {
#     "params": "dict。検査対象の値を持つ取得計画の入力。",
#     "key": "str。検査するキー名。"
#   },
#   "戻り値": "検査を通った値（str）。params の値をそのまま返す。",
#   "副作用": "なし。",
#   "エラー": "値が str でなければ TypeError。空文字や空白だけなら ValueError。"
# }
def _require_text(params, key):
    value = params[key]
    # 文字列以外は取得計画に使えないので、型の誤りとして知らせる。
    if not isinstance(value, str):
        raise TypeError(f"{key} は str で指定してください")
    # 空文字（空白だけを含む場合も含む）は計画に意味がないので弾く。
    if not value.strip():
        raise ValueError(f"{key} が空文字です")
    return value


# run
# {
#   "責務": "パラメータ辞書から取得計画を作り、repo・filename・保存先・revision を返す。",
#   "処理": "params が dict か確認し、必須キーの有無と空文字を検査する。revision は無ければ main にする。token は計画に含めず、params も変更しない。",
#   "引数": {
#     "params": "dict。キー repo（例: owner/name）、filename（dest_dir からの相対パス）、dest_dir（保存先のディレクトリ）を必須で含む。revision は任意（省略時は main）。token が含まれていても無視する。"
#   },
#   "戻り値": "{\"plan\": {\"repo\": str, \"filename\": str, \"dest_dir\": str, \"revision\": str}} の形の dict。",
#   "副作用": "なし。params を変更しない。ネットワークにも触れない。",
#   "エラー": "params が dict でなければ TypeError。必須キーが無い、または空文字なら ValueError。値が str でなければ TypeError。",
#   "補足": "秘密（token）を戻り値に含めないため、token は読みも返しもしない。"
# }
def run(params: dict) -> dict:
    # 辞書かどうかを先に確かめる。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必須キーが揃っているかを確かめる。
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError("params に必要なキーがありません: " + ", ".join(missing))

    # 必須の値を一つずつ検査する。
    repo = _require_text(params, "repo")
    filename = _require_text(params, "filename")
    dest_dir = _require_text(params, "dest_dir")

    # revision は省かれた時、または空の時だけ既定値の main にする。
    revision = params.get("revision")
    if revision is None or (isinstance(revision, str) and not revision.strip()):
        revision = _DEFAULT_REVISION
    elif not isinstance(revision, str):
        raise TypeError("revision は str で指定してください")

    # 新しい dict を組み立てて返す。token はここには含めない。
    return {
        "plan": {
            "repo": repo,
            "filename": filename,
            "dest_dir": dest_dir,
            "revision": revision,
        }
    }
