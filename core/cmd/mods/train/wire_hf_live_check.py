
# Hugging Face の config.json 確認（hf_live_check.fetch_config）を呼び出す前の検査部分を担う配線モジュール。
# 通信は行わず、params の repo・revision を検査して確認対象の値だけを返す。token は返さない。

OP_NAME = "utility_hf_live_check_op"

# 版が指定されなかった時に使う既定の版
DEFAULT_REVISION = "main"


# {"責務":{"run":"params から確認対象のリポジトリと版を取り出し、検査して返す"},
#  "処理":["params が dict か検査し、dict でなければ TypeError を送出する","repo が無い・空文字なら ValueError を送出する","revision が無ければ main を使い、指定があれば空文字を禁じる","repo と revision だけを含む結果を返す（token は含めない）","params は変更しない"],
#  "引数":{"params":"repo（必須）と revision（任意）を持つ dict"},
#  "戻り値":{"check":{"repo":"リポジトリ名（str）","revision":"版（str、既定 main）"}},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"TypeError":"params が dict でない場合","ValueError":"repo が無い・空、または revision が空文字・文字列以外の場合"},
#  "補足":"通信は行わない。取得は hf_live_check.fetch_config が担当する"}
def run(params):
    # 入力が dict でなければ、キーを取り出せないので TypeError にする
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # repo は必須で、空文字や空白だけの文字列も受け付けない
    repo = params.get("repo")
    if not isinstance(repo, str) or repo.strip() == "":
        raise ValueError("repo は空でない文字列で指定してください")

    # revision が無い（None を含む）時は既定の main を使う
    revision = params.get("revision")
    if revision is None:
        revision = DEFAULT_REVISION
    # 指定された revision は空でない文字列でなければならない
    elif not isinstance(revision, str) or revision.strip() == "":
        raise ValueError("revision は空でない文字列で指定してください")

    # token は結果に含めず、検査した値だけを返す
    return {"check": {"repo": repo, "revision": revision}}
