# 配信の共通の堅牢化（U152）。同時に一つだけ生成を行う枠と、要求の大きさの検査を、配信のすべての入口で揃える。
# {"責務":{"module":"配信サーバーが共有する、同時処理の枠（非ブロッキング）と要求の大きさの上限"},
#  "処理":["生成の枠を、他の要求が使っていなければ取る（使っていれば 429 を返す側が判断する）","取った枠は処理の後で必ず返す"],
#  "引数":{},"戻り値":{"slot":"with で使う枠（取れたら True）"},"副作用":{"状態":"プロセス内の枠（ロック）を取る・返す"},
#  "エラー":"なし（取れない時は False を返し、呼出し側が 429 にする）"}
import contextlib
import select
import socket
import threading

MAX_BODY = 64 * 1024  # 要求の本文の上限（バイト）
_GEN_LOCK = threading.Lock()


# {"責務":{"slot":"生成の枠を非ブロッキングで取り、終わったら返す"},"引数":{},
#  "戻り値":"取れた時 True、他の要求が使っている時 False（with 文で使う）","副作用":{"状態":"ロックを取って返す"},"エラー":"なし"}
@contextlib.contextmanager
def slot():
    got = _GEN_LOCK.acquire(blocking=False)
    try:
        yield got
    finally:
        if got:
            _GEN_LOCK.release()


# {"責務":{"length_ok":"Content-Length が 1 以上 MAX_BODY 以下の整数かを確かめる"},"引数":{"value":"ヘッダの値"},
#  "戻り値":"（ok, 長さ）の組","エラー":"なし（不正は ok が False）"}
def length_ok(value):
    try:
        n = int(value)
    except (TypeError, ValueError):
        return False, 0
    return (0 < n <= MAX_BODY), n


# {"責務":{"client_gone":"クライアントが接続を閉じたか（切断）を、読み取りの終端で調べる（U530）"},
#  "処理":["待たずに（タイムアウト 0）読めるかを調べる","読める時は 1 バイトを消費せずに覗く","覗いて空なら相手が閉じた（切断）","覗いて切断のエラーなら切断。データがあれば（先送りの要求）切断ではない"],
#  "引数":{"sock":"要求を受けているソケット（ハンドラの connection）"},"戻り値":"切れていれば True、続いていれば False",
#  "副作用":"なし（データは消費しない）","補足":"要求の本文を読み終えた後に使う。ソケットが使えない・閉じ済みの時は切れたものとして True を返す"}
def client_gone(sock):
    try:
        readable, _, _ = select.select([sock], [], [], 0)
        if not readable:
            return False
        return sock.recv(1, socket.MSG_PEEK) == b""
    except (OSError, ValueError):
        return True
