# Hugging Face の config.json を標準ライブラリだけで取得する確認用モジュール（U3711）。
# 公開リポジトリの config.json を HTTPS で読み、JSON として返す。TLS 検証は既定のまま使い、プロキシ設定にも触れない。
# 標準ライブラリ（urllib・json）だけを使う。

import json
import urllib.error
import urllib.request

from hf_token_source import redact


# {"責務":{"_raise_redacted":"例外文からトークンの値を伏せ字にしてから ValueError を送出する"},
#  "処理":["token が空でなければ、文中のトークンを redact で *** に置き換える","ValueError を送出し、元の例外の連鎖は切る"],
#  "引数":{"message":"例外文（トークンを含みうる）","token":"送信に使ったトークン（None なら伏せない）"},
#  "戻り値":"なし（必ず例外を送出する）",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"常に送出する（文はトークンを含まない）"}}
def _raise_redacted(message, token):
    # トークンを送った時は、例外文に値が残らないように伏せる
    if token:
        message = redact(message, token)
    raise ValueError(message) from None


# {"責務":{"_build_url":"リポジトリ名と版から config.json の取得 URL を組み立てる"},
#  "処理":["repo と revision を URL のパスに入れる","config.json のパスを末尾に付ける"],
#  "引数":{"repo":"リポジトリ名（例: gpt2）","revision":"版（ブランチ名やコミット）"},
#  "戻り値":"取得先の HTTPS URL（str）",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"}}
def _build_url(repo, revision):
    return f"https://huggingface.co/{repo}/resolve/{revision}/config.json"


# {"責務":{"_map_http_error":"HTTP エラーの状態コードを日本語の ValueError に変換する"},
#  "処理":["401・403 は認証の不足として扱う","404 は見つからない旨として扱う","その他は状態コードを含めて扱う"],
#  "引数":{"code":"HTTP の状態コード","repo":"エラー文に出すリポジトリ名"},
#  "戻り値":"送出する ValueError の本文（str）",
#  "エラー":{}}
def _map_http_error(code, repo):
    # 認証が必要、または権限がない場合
    if code in (401, 403):
        return f"Hugging Face の {repo} にアクセスできません（HTTP {code}）。認証情報かアクセス権を確認してください"
    # リポジトリまたは版が存在しない場合
    if code == 404:
        return f"Hugging Face に {repo} が見つかりません（HTTP 404）。リポジトリ名と版を確認してください"
    return f"Hugging Face の {repo} の取得に失敗しました（HTTP {code}）"


# {"責務":{"fetch_config":"Hugging Face から config.json を取得し、JSON として返す"},
#  "処理":["_build_url で URL を作る","token が与えられた時だけ Authorization ヘッダーを付ける","HTTPS で GET し、本文を JSON として読む","401・403・404 は ValueError に変換する"],
#  "引数":{"repo":"リポジトリ名（例: gpt2）","revision":"版（既定 main）","token":"任意のアクセストークン（None なら付けない）","timeout":"通信の待ち時間（秒）"},
#  "戻り値":"パースした config.json（dict）",
#  "副作用":{"ファイル":"なし","ネットワーク":"Hugging Face へ HTTPS の GET を 1 回送る"},
#  "エラー":{"ValueError":"401・403・404 の場合、または通信・JSON の失敗を日本語で伝える場合"}}
def fetch_config(repo, revision="main", token=None, timeout=20):
    url = _build_url(repo, revision)
    headers = {}
    # トークンが指定された時だけ認証ヘッダーを付ける
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
    except urllib.error.HTTPError as e:
        _raise_redacted(_map_http_error(e.code, repo), token)
    except urllib.error.URLError as e:
        _raise_redacted(f"Hugging Face への接続に失敗しました: {e.reason}", token)
    try:
        return json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        _raise_redacted(f"{repo} の config.json を JSON として読めません", token)
