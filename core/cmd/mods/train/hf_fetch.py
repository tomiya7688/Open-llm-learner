"""Hugging Face の公開モデルから config.json を取得し、dict として返す。

取得の通信は差し替え可能な transport で行う。既定の transport は urllib.request を使い、
試験では偽の transport を注入して、ネットワークには出ない。
標準ライブラリのみに依存する。
"""

import json
import re
import urllib.request


# 取得先の基底 URL。
_BASE_URL = "https://huggingface.co"

# 通信のタイムアウト秒数。
_TIMEOUT_SECONDS = 20

# repo_id の形式（owner/name、英数字・-・_・. のみ）。
_REPO_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")


# _check_repo_id
# {
#   "責務": "repo_id が owner/name の形式であることを確かめる。",
#   "処理": "正規表現で英数字・-・_・. だけからなる owner と name を検査し、外れたら ValueError にする。",
#   "引数": {
#     "repo_id": "str。検査するリポジトリ ID（例: owner/name）。"
#   },
#   "戻り値": "なし。検査を通ればそのまま戻る。",
#   "副作用": "なし。",
#   "エラー": "形式が合わない、または str でなければ ValueError（日本語メッセージ）。"
# }
def _check_repo_id(repo_id):
    # 文字列でなければ形式が合わないので、同じ ValueError で知らせる。
    if not isinstance(repo_id, str) or not _REPO_ID_PATTERN.fullmatch(repo_id):
        raise ValueError("repo_id は owner/name の形式（英数字・-・_・. のみ）で指定してください")
    # "." や ".." は URL のパス区切りとして働くので、owner・name に使えない。
    if any(part in (".", "..") for part in repo_id.split("/")):
        raise ValueError("repo_id の owner・name に . や .. は使えません")


# _default_transport
# {
#   "責務": "config.json の URL を取得し、本文のバイト列を返す既定の transport。",
#   "処理": "token が空でない str の時だけ Authorization: Bearer ヘッダーを付け、20 秒のタイムアウトで GET する。",
#   "引数": {
#     "url": "str。取得する URL。",
#     "token": "str または None。Hugging Face のアクセストークン。ヘッダーにのみ使い、ログや戻り値には出さない。"
#   },
#   "戻り値": "tuple (status, body)。status は int の HTTP ステータス、body は bytes の本文。",
#   "副作用": "ネットワークへの HTTPS 通信を行う。",
#   "エラー": "HTTP エラーは status を返す形で扱い、通信そのものの失敗は urllib の例外をそのまま送出する。"
# }
def _default_transport(url, token=None):
    headers = {}
    # token は空でない str の時だけ付ける。
    if isinstance(token, str) and token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=_TIMEOUT_SECONDS) as response:
        return response.status, response.read()


# fetch_config
# {
#   "責務": "公開モデルの config.json を取得し、JSON オブジェクトを dict として返す。",
#   "処理": "repo_id の形式を検査し、transport で config.json を取得する。ステータスが 200 以外なら RuntimeError、本文が JSON オブジェクトでなければ ValueError にする。",
#   "引数": {
#     "repo_id": "str。owner/name 形式のリポジトリ ID。",
#     "token": "str または None。省略可。空でない str の時だけ Bearer 認証に使う。",
#     "transport": "callable または None。(url, token) を受け取り (status, body) を返す関数。None なら既定の urllib 実装を使う。"
#   },
#   "戻り値": "dict。config.json の内容（JSON オブジェクト）。",
#   "副作用": "transport 経由で通信を行う（既定では HTTPS）。ファイルは書かない。",
#   "エラー": "repo_id が不正なら ValueError。ステータスが 200 以外なら RuntimeError。本文が JSON でない、または JSON オブジェクトでなければ ValueError。いずれも token は含めない。",
#   "補足": "token はログにも戻り値にもエラー文にも出さない。"
# }
def fetch_config(repo_id, token=None, transport=None):
    # 形式が合わない repo_id は通信の前に弾く。
    _check_repo_id(repo_id)

    # transport が無ければ既定の urllib 実装を使う。
    if transport is None:
        transport = _default_transport
    url = f"{_BASE_URL}/{repo_id}/resolve/main/config.json"

    status, body = transport(url, token)

    # 200 以外は取得失敗として知らせる。token は文面に含めない。
    if status != 200:
        raise RuntimeError(f"config.json の取得に失敗しました（HTTP {status}）")

    # 本文を JSON として読む。失敗時のメッセージには本文やトークンを含めない。
    try:
        data = json.loads(body)
    except (ValueError, TypeError) as exc:
        raise ValueError("config.json が正しい JSON ではありません") from exc

    # JSON オブジェクト（dict）以外は受け付けない。
    if not isinstance(data, dict):
        raise ValueError("config.json の内容が JSON オブジェクトではありません")
    return data
