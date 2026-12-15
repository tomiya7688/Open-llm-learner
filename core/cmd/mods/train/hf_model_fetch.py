# Hugging Face のモデルファイルを再開できる形で取得する（U3811）。
# urllib で HTTPS から取得し、途中まで取れた分は「<ファイル名>.part」に残して、次の実行で Range ヘッダにより続きから取る。
# 全体を取れた時だけ最終的な名前に変える。トークンは表示やエラーに出さない。

import http.client
import os
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from hf_token_source import redact

# 取得元の基底 URL（試験では同じ形の別サーバに差し替える）
BASE_URL = "https://huggingface.co"
# 取得時に送る User-Agent（個人情報を含めない汎用の名前）
USER_AGENT = "oll-model-fetch/1.0"


# {"責務":{"_StripAuthOnCrossHostRedirect":"リダイレクト先が別のホストの時は Authorization を送らない"},
#  "処理":["標準の HTTPRedirectHandler で新しい Request を作る","ホストが変わったら Authorization ヘッダを取り除く"],
#  "引数":{},"戻り値":{},
#  "副作用":{"ネットワーク":"なし（リダイレクトの Request を作るだけ）"},
#  "補足":"HF の取得はCDNへリダイレクトされるため、トークンを別ホストへ渡さないようにする"}
class _StripAuthOnCrossHostRedirect(urllib.request.HTTPRedirectHandler):

    # リダイレクト先の Request を作り、ホストが変わる時は Authorization を外す
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new_req = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new_req is None:
            return None
        # 同じホストでなければ、トークンを渡さない
        if urlsplit(newurl).netloc != urlsplit(req.full_url).netloc:
            new_req.headers.pop("Authorization", None)
        return new_req


# {"責務":{"_message_for_status":"認証・アクセス・未検出の HTTP ステータスを日本語の説明にする"},
#  "処理":["401・403・404 のそれぞれに説明文を選ぶ","トークンが与えられていれば伏せ字に置き換える"],
#  "引数":{"code":"HTTP ステータス（int）","repo":"リポジトリ名（str）","filename":"ファイル名（str）","token":"トークン（str または None）"},
#  "戻り値":"日本語の説明（str）",
#  "副作用":{},
#  "補足":"説明文にトークンを含めないため、必ず redact を通す"}
def _message_for_status(code, repo, filename, token):
    if code == 401:
        msg = f"認証に失敗しました（HTTP 401）。トークンが正しいか確かめてください。repo={repo} file={filename}"
    elif code == 403:
        msg = f"アクセスが拒否されました（HTTP 403）。モデルの利用条件への同意やトークンの権限を確かめてください。repo={repo} file={filename}"
    else:
        msg = f"ファイルが見つかりません（HTTP 404）。リポジトリ名・ファイル名・revision を確かめてください。repo={repo} file={filename}"
    if token:
        msg = redact(msg, token)
    return msg


# {"責務":{"_parse_content_range":"Content-Range ヘッダから開始位置と全体のサイズを取り出す"},
#  "処理":["'bytes 開始-終了/全体' の形式を読む","全体が '*' や形式不正の時は None を返す"],
#  "引数":{"value":"Content-Range ヘッダの値（str または None）"},
#  "戻り値":"(開始位置, 全体のサイズ) の組。全体が不明なら None（タプルの要素は int または None）",
#  "副作用":{},
#  "エラー":"形式が不正な時は例外を送出せず (None, None) を返す"}
def _parse_content_range(value):
    if not value or not value.startswith("bytes "):
        return None, None
    try:
        span, _, total = value[len("bytes "):].partition("/")
        start = int(span.split("-", 1)[0])
        return start, (int(total) if total.isdigit() else None)
    except ValueError:
        return None, None


# {"責務":{"fetch_file":"HF の 1 ファイルを dest_dir に再開できる形で取得し、完了時に最終名にする"},
#  "処理":["URL を組み立てる（repo・revision・filename）","<filename>.part があれば Range でその続きを要求する","200 なら先頭から書き直し、206 なら追記する","受信データを chunk ごとに .part へ書く","Content-Length（206 なら Content-Range の全体）と書いた量を比べる","一致した時だけ .part を最終名へ置き換える"],
#  "引数":{"repo":"リポジトリ名（例: owner/name）","filename":"取得するファイル名（dest_dir からの相対パス）","dest_dir":"保存先のディレクトリ","revision":"ブランチ・タグ・コミットの名前（既定は main）","token":"Bearer トークン（None なら送らない）","timeout":"接続と読み取りのタイムアウト秒（既定 60）","chunk":"一回に読む量のバイト数（既定 1MiB）","progress":"進捗の通知関数 progress(done, total)。chunk ごとに、書いた累計バイト数と全体のバイト数（不明なら None）で呼ぶ（既定 None は何もしない）"},
#  "戻り値":"最終的に保存したファイルのパス（str）",
#  "副作用":{"ファイル":"dest_dir/filename.part を作り・追記し、完了時に dest_dir/filename へ名前を変える","ネットワーク":"HTTPS で huggingface.co（BASE_URL）へ GET する"},
#  "エラー":{"401・403・404":"ValueError（トークンを含まない日本語の説明）","途中で止まった・サイズ不一致":"OSError（.part は残し、次回に続きから取れる）"},
#  "補足":"TLS 検証は既定のまま。HTTPS_PROXY 等の環境変数も標準の urllib の動きに任せる。progress を省くと従来と同じ動きになる"}
def fetch_file(repo, filename, dest_dir, revision="main", token=None, timeout=60, chunk=1 << 20, progress=None):
    url = f"{BASE_URL}/{repo}/resolve/{revision}/{filename}"
    final = os.path.join(dest_dir, filename)
    part = final + ".part"
    os.makedirs(os.path.dirname(final), exist_ok=True)

    # 途中まで取れた .part があれば、その続きを要求する
    offset = os.path.getsize(part) if os.path.exists(part) else 0
    headers = {"User-Agent": USER_AGENT}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if offset > 0:
        headers["Range"] = f"bytes={offset}-"

    opener = urllib.request.build_opener(_StripAuthOnCrossHostRedirect)
    try:
        resp = opener.open(urllib.request.Request(url, headers=headers), timeout=timeout)
    except urllib.error.HTTPError as e:
        # 範囲が不正（.part が既に全体より大きい等）なら .part を捨てて先頭から取り直す
        code = e.code
        e.close()
        if code == 416 and offset > 0:
            os.remove(part)
            return fetch_file(repo, filename, dest_dir, revision, token, timeout, chunk, progress)
        if code in (401, 403, 404):
            raise ValueError(_message_for_status(code, repo, filename, token)) from None
        raise OSError(f"HTTP {code} で取得できませんでした。repo={repo} file={filename}") from None

    with resp:
        # 206 なら続きとして追記し、200 なら先頭から書き直す
        if resp.status == 206 and offset > 0:
            start, total = _parse_content_range(resp.headers.get("Content-Range"))
            if start != offset:
                raise OSError("サーバの応答範囲が .part の続きと一致しませんでした。.part を消して再実行してください。")
            mode = "ab"
            written = offset
        else:
            mode = "wb"
            written = 0
            length = resp.headers.get("Content-Length")
            total = int(length) if length and length.isdigit() else None

        # 受信分は chunk ごとに書く。途中で切れても .part に残る
        try:
            with open(part, mode) as f:
                while True:
                    data = resp.read(chunk)
                    if not data:
                        break
                    f.write(data)
                    written += len(data)
                    # 進捗の通知は書けた chunk ごとに一度だけ（progress が無ければ何もしない）
                    if progress is not None:
                        progress(written, total)
        except (http.client.HTTPException, OSError) as e:
            raise OSError(f"取得が途中で止まりました。.part を残したので、再実行すると続きから取ります: {type(e).__name__}") from e

    # 受信量が全体のサイズと一致した時だけ最終名にする
    if total is not None and written != total:
        raise OSError(f"サイズが一致しません（受信 {written} / 期待 {total} バイト）。.part を残したので、再実行すると続きから取ります。")
    os.replace(part, final)
    return final
