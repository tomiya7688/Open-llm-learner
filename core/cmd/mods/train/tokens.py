# 配信トークンを利用者ごとに分け、名前付きで複数持つための小さな部品（U543）。
# {"責務":{"module":"環境変数の文字列から「名前=トークン」の表を作り、Bearer ヘッダから利用者の名前を引く"},
#  "処理":["OLL_SERVE_TOKENS（改行か , 区切りの 名前=トークン）と OLL_SERVE_TOKEN（1 つ）を読む","トークンは 16 文字以上、名前は英数字・_・.・- の 1〜32 文字を要求する","照合は全件を定数時間で比べ、一致した名前だけを返す"],
#  "引数":{},"戻り値":{},"副作用":{"なし":"外部通信もファイル書込みもしない"},
#  "エラー":"設定の誤りは ValueError（理由に名前は含めるがトークンの値は含めない）",
#  "補足":["トークンの値は保存・ログ出力しない。監査記録に残すのは名前だけ","OLL_SERVE_TOKEN だけの時の利用者名は default"]}
import datetime
import hmac
import os
import re

TOKENS_ENV = "OLL_SERVE_TOKENS"  # 名前=トークン の組を改行または , で区切った設定
TOKEN_ENV = "OLL_SERVE_TOKEN"  # 従来の 1 つだけのトークン（名前は default）
FILE_ENV = "OLL_SERVE_TOKENS_FILE"  # 名前=トークン の表を書いたファイル（起動時と SIGHUP で読む。U569）
DEFAULT_NAME = "default"  # 単一トークンの利用者名
MIN_TOKEN = 16  # トークンの最短の文字数
EXP_MARK = "@exp:"  # トークンの後ろに期限を足す印（名前=トークン@exp:2026-12-31T00:00:00Z。U560）
EXP_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")  # 期限の形（UTC・秒まで）
NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,32}$")  # 利用者名の形（個人情報を入れにくい短い識別子）


# {"責務":{"parse_tokens":"「名前=トークン」の並びを {名前: トークン} の辞書にする"},
#  "処理":["改行と , で分けて空の項目を飛ばす","最初の = で名前とトークンに分け、形と長さを検査する","名前の重複・トークンの重複を拒否する"],
#  "引数":{"text":"設定の文字列（None や空は空の辞書）"},"戻り値":{"table":"名前からトークンへの辞書"},
#  "エラー":{"ValueError":"= が無い・名前が不正・トークンが 16 文字未満・重複（理由にトークンの値は入れない）"}}
def parse_tokens(text):
    return parse_tokens_ex(text)[0]


# {"責務":{"parse_expiry":"期限の文字列（YYYY-MM-DDTHH:MM:SSZ・UTC）を検査し、同じ形のまま返す（U560）"},
#  "処理":["形を正規表現で確かめる","暦として正しい日時かを strptime で確かめる（2026-02-30 などは拒否）"],
#  "引数":{"text":"期限の文字列"},"戻り値":{"exp":"検査済みの期限（文字列。辞書順が時刻順になる）"},
#  "エラー":{"ValueError":"形が不正（理由に値は含めない）"}}
def parse_expiry(text):
    if not EXP_RE.match(text):
        raise ValueError("期限は YYYY-MM-DDTHH:MM:SSZ（UTC）の形にしてください")
    try:
        datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise ValueError("期限が暦として正しくありません")
    return text


# {"責務":{"parse_tokens_ex":"「名前=トークン[@exp:期限]」の並びを、トークンの表と期限の表にする（U560）"},
#  "処理":["parse_tokens と同じ分割・検査をする","トークンの末尾の @exp:期限 を切り離し、parse_expiry で検査する（期限が無ければ無期限）","期限の付いた名前だけを期限の表に入れる"],
#  "引数":{"text":"設定の文字列"},"戻り値":{"table":"名前からトークンへの辞書","expiry":"名前から期限（文字列）への辞書"},
#  "エラー":{"ValueError":"parse_tokens と同じ。期限の形が不正（理由にトークン・期限の値は入れない）"}}
def parse_tokens_ex(text):
    table = {}
    expiry = {}
    if not text:
        return table, expiry
    for item in re.split(r"[\n,]", text):
        item = item.strip()
        if not item:
            continue
        name, sep, token = item.partition("=")
        name = name.strip()
        if not sep or not NAME_RE.match(name):
            raise ValueError("トークンの設定は 名前=トークン の形にしてください（名前は英数字・_・.・- の 1〜32 文字）")
        if EXP_MARK in token:
            token, _, exp_text = token.rpartition(EXP_MARK)
            try:
                expiry[name] = parse_expiry(exp_text.strip())
            except ValueError as exc:
                raise ValueError(f"利用者 {name} の{exc}")
        if len(token) < MIN_TOKEN:
            raise ValueError(f"利用者 {name} のトークンは {MIN_TOKEN} 文字以上にしてください")
        if name in table:
            raise ValueError(f"利用者名 {name} が重複しています")
        if token in table.values():
            raise ValueError(f"利用者 {name} のトークンが他の利用者と同じです")
        table[name] = token
    return table, expiry


# {"責務":{"read_token_file":"OLL_SERVE_TOKENS_FILE のファイルを UTF-8 の文字列として読む（無ければ空）"},
#  "処理":["環境変数が空ならファイルを読まない","読めなければ理由（OS の説明）だけを ValueError にする"],
#  "引数":{"path":"ファイルのパス（None や空は読まない）"},"戻り値":{"text":"ファイルの中身（無い時は空文字）"},
#  "エラー":{"ValueError":"読めない（パスと OS の理由。トークンの値は含めない）"}}
def read_token_file(path):
    if not path:
        return ""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"{FILE_ENV} のファイルを読めません: {getattr(exc, 'strerror', None) or type(exc).__name__}")


# {"責務":{"load_from_env":"環境変数とファイルから利用者の表を作る（起動時と SIGHUP の読み直しに使う）"},
#  "処理":["OLL_SERVE_TOKENS と OLL_SERVE_TOKENS_FILE の中身を、改行で続けて parse_tokens で読む（重複は拒否）","OLL_SERVE_TOKEN があれば default として足す（名前の重複は拒否）","空の表は返す（呼び出し側が読み直しで空を拒否する）"],
#  "引数":{"environ":"環境変数の辞書（省略時は os.environ）"},"戻り値":{"table":"空なら認証なし"},
#  "エラー":{"ValueError":"parse_tokens・ファイルの読込みと同じ。default の重複"},
#  "補足":["環境変数の値は起動後に変わらないため、読み直しで変わるのはファイルの中身だけ"]}
def load_from_env(environ=None):
    return load_with_expiry(environ)[0]


# {"責務":{"load_with_expiry":"load_from_env と同じ表に、名前ごとの期限の表を添えて返す（U560）"},
#  "処理":["環境変数とファイルを parse_tokens_ex で読む（期限は 名前=トークン@exp:期限）","OLL_SERVE_TOKEN の default は無期限"],
#  "引数":{"environ":"環境変数の辞書（省略時は os.environ）"},"戻り値":{"table":"名前からトークン","expiry":"名前から期限（無期限の名前は入らない）"},
#  "エラー":{"ValueError":"load_from_env と同じ。期限の形が不正"},"補足":["失効は、表から名前を消して SIGHUP で読み直すことで行う（U569）"]}
def load_with_expiry(environ=None):
    env = os.environ if environ is None else environ
    text = "\n".join(part for part in (env.get(TOKENS_ENV), read_token_file(env.get(FILE_ENV))) if part)
    table, expiry = parse_tokens_ex(text)
    single = env.get(TOKEN_ENV)
    if single:
        if len(single) < MIN_TOKEN:
            raise ValueError(f"{TOKEN_ENV} は {MIN_TOKEN} 文字以上にしてください")
        if DEFAULT_NAME in table:
            raise ValueError(f"利用者名 {DEFAULT_NAME} が重複しています")
        if single in table.values():
            raise ValueError(f"{TOKEN_ENV} のトークンが他の利用者と同じです")
        table[DEFAULT_NAME] = single
    return table, expiry


# {"責務":{"identify":"Authorization ヘッダの Bearer トークンから利用者の名前を引く"},
#  "処理":["Bearer で始まらなければ None","全ての利用者と hmac.compare_digest で比べ、途中で打ち切らない"],
#  "引数":{"header":"Authorization ヘッダの値（無ければ None）","table":"名前からトークンへの辞書"},
#  "戻り値":{"name":"一致した利用者の名前。不一致は None"},"補足":["打ち切らないのは、一致位置による時間差を避けるため"]}
def identify(header, table):
    if not isinstance(header, str) or not header.startswith("Bearer "):
        return None
    given = header[7:].encode("utf-8")
    found = None
    for name, token in table.items():
        if hmac.compare_digest(given, token.encode("utf-8")):
            found = name
    return found


# {"責務":{"is_expired":"期限を過ぎているかを判定する（U560）"},
#  "処理":["期限が無ければ False","now が期限以上なら True（期限ちょうどの時刻は期限切れ）"],
#  "引数":{"name":"利用者名","expiry":"名前から期限（YYYY-MM-DDTHH:MM:SSZ）への辞書（None は無期限）","now":"現在時刻（同じ形の文字列。省略時は UTC の今）"},
#  "戻り値":{"expired":"期限切れなら True"},"補足":["同じ形の文字列は辞書順が時刻順なので、文字列のまま比べる"]}
def is_expired(name, expiry, now=None):
    if not expiry or name not in expiry:
        return False
    if now is None:
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return now >= expiry[name]
