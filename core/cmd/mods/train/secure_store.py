# 保存データの暗号化（U2107）。文字列をパスワードで暗号化してファイルへ保存し、読み出す。
# {"責務":{"module":"パスワードから鍵を作り、cryptography の Fernet（認証付き対称暗号）で文字列を暗号化して原子的に保存し、読み出す"},
#  "処理":["パスワードは 8 文字以上であることを確かめる","ランダムな salt から hashlib.scrypt で 32 バイトの鍵を作る","鍵を Fernet の形式に変換して暗号化する","salt と暗号文を 1 つのファイルへ原子的に書く"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"seal は path を原子的に置き換える。平文は一時ファイルに書かない"}}
import base64
import hashlib
import os

from cryptography.fernet import Fernet, InvalidToken

from atomic_io import atomic_write

# {"定数":{"SALT_BYTES":"salt のバイト数","MIN_PASSWORD_LENGTH":"パスワードの最小文字数","SCRYPT_N":"scrypt の CPU/メモリコスト","SCRYPT_R":"scrypt のブロックサイズ","SCRYPT_P":"scrypt の並列度","KEY_BYTES":"鍵のバイト数（Fernet は 32 バイト）"}}
SALT_BYTES = 16
MIN_PASSWORD_LENGTH = 8
SCRYPT_N = 2 ** 14
SCRYPT_R = 8
SCRYPT_P = 1
KEY_BYTES = 32


# {"責務":{"_derive_key":"パスワードと salt から Fernet 用の鍵を作る"},
#  "処理":["hashlib.scrypt で鍵の生バイト列を作る","urlsafe base64 で Fernet の鍵の形式にする"],
#  "引数":{"password":"利用者のパスワード（文字列）","salt":"salt のバイト列"},
#  "戻り値":{"型":"bytes","内容":"Fernet の鍵（base64 の 32 バイト）"},
#  "エラー":{"ValueError":"パスワードが短い場合"}}
def _derive_key(password, salt):
    _check_password(password)
    raw = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=KEY_BYTES,
    )
    return base64.urlsafe_b64encode(raw)


# {"責務":{"_check_password":"パスワードが文字列で最小文字数以上かを確かめる"},
#  "処理":["文字列でなければ拒否する","最小文字数より短ければ拒否する"],
#  "引数":{"password":"確かめるパスワード"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"文字列でない、または 8 文字未満の場合"}}
def _check_password(password):
    # 文字列以外や短すぎるパスワードは鍵の強度を保てないため拒否する
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError("パスワードは %d 文字以上の文字列にしてください" % MIN_PASSWORD_LENGTH)


# {"責務":{"seal":"文字列をパスワードで暗号化し、path へ原子的に保存する"},
#  "処理":["パスワードを確かめる","ランダムな salt を作り、鍵を導く","文字列を UTF-8 にして Fernet で暗号化する","salt と暗号文を path へ原子的に書く"],
#  "引数":{"path":"保存先のパス","password":"パスワード（8 文字以上）","text":"保存する文字列"},
#  "戻り値":{"型":"なし"},
#  "副作用":{"ファイル":"path を原子的に置き換える。失敗時は path を変えず、一時ファイルも残さない"},
#  "エラー":{"ValueError":"パスワードが短い場合"}}
def seal(path, password, text):
    _check_password(password)
    if not isinstance(text, str):
        raise ValueError("保存する値は文字列にしてください")
    salt = os.urandom(SALT_BYTES)
    token = Fernet(_derive_key(password, salt)).encrypt(text.encode("utf-8"))
    # 先頭に salt を置き、後ろに暗号文を続けて 1 つのファイルにする
    atomic_write(path, salt + token)


# {"責務":{"open_sealed":"seal で保存したファイルをパスワードで復号して文字列を返す"},
#  "処理":["パスワードを確かめる","ファイルを読み、salt と暗号文に分ける","鍵を導いて復号し、UTF-8 の文字列にする"],
#  "引数":{"path":"読むファイルのパス","password":"パスワード（8 文字以上）"},
#  "戻り値":{"型":"str","内容":"復号した文字列"},
#  "エラー":{"ValueError":"パスワードが短い、間違っている、ファイルが壊れている場合"}}
def open_sealed(path, password):
    _check_password(password)
    with open(path, "rb") as f:
        data = f.read()
    # salt より短いファイルは seal で作られていないため壊れていると判断する
    if len(data) <= SALT_BYTES:
        raise ValueError("保存データが壊れています")
    salt, token = data[:SALT_BYTES], data[SALT_BYTES:]
    try:
        plain = Fernet(_derive_key(password, salt)).decrypt(token)
    except InvalidToken:
        # 間違ったパスワードと改ざんされた暗号文は区別せず同じ例外にする
        raise ValueError("パスワードが違うか、保存データが壊れています") from None
    try:
        return plain.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("保存データが壊れています") from None
