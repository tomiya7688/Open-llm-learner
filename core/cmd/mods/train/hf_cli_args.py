# Hugging Face 取得の CLI の引数を読む純粋な関数（U3724）。通信・ファイルの読み書きはしない。
import re
from collections.abc import Mapping

# 配布元の形（組織名/モデル名。英数字・.・_・- のみ）
_REPO_PATTERN = re.compile(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+")
# 利用者が指定できるフラグと、結果の dict のキーの対応
_FLAG_KEYS = {"--repo": "repo", "--revision": "revision", "--out-dir": "out_dir"}
_DEFAULT_REVISION = "main"
_DEFAULT_OUT_DIR = "hf_out"
_TOKEN_ENV = "HF_TOKEN"


# {"責務":{"_read_flags":"コマンドライン引数から対応するフラグの値を取り出す（トークンは受け付けない）"},
#  "処理":["各要素が str か確かめる","--name=value と --name value の両方を読む","不明なフラグ・位置引数を拒否する",
#          "同じフラグの重複を拒否する","値がない・値が別のフラグの形の時は拒否する"],
#  "引数":{"argv":"コマンドライン引数の list か tuple（先頭にプログラム名は含まない）"},
#  "戻り値":{"values":"キーがフラグに対応する名前（repo・revision・out_dir）、値は指定がなければ None の dict"},
#  "副作用":{"対象":"なし"},
#  "エラー":{"ValueError":"argv の形が不正、不明なフラグ、位置引数、値がない、重複指定"},
#  "補足":["エラー文には引数の値を含めない（トークンを表示しないため）", "--token は不明なフラグとして拒否する"]}
def _read_flags(argv):
    # 引数の列は list か tuple でなければ順に読めない
    if not isinstance(argv, (list, tuple)):
        raise ValueError("argv は list である必要があります")
    values = {key: None for key in _FLAG_KEYS.values()}
    index = 0
    while index < len(argv):
        item = argv[index]
        # 各引数は文字列でなければならない
        if not isinstance(item, str):
            raise ValueError("argv の各要素は str である必要があります")
        # --name=value の形なら、= より前をフラグ名として読む
        if item.startswith("--") and "=" in item:
            flag, value = item.split("=", 1)
        else:
            flag, value = item, None
        # 対応しないフラグと位置引数は値を出さずに拒否する
        if flag not in _FLAG_KEYS:
            raise ValueError("不明な引数です（--repo・--revision・--out-dir のみ指定できます）")
        key = _FLAG_KEYS[flag]
        # 値が別に与えられる形なら、次の要素を値として読む
        if value is None:
            index += 1
            if index >= len(argv):
                raise ValueError(f"{flag} には値が必要です")
            value = argv[index]
            # 次の要素が別のフラグなら、値の指定が漏れている
            if not isinstance(value, str) or value.startswith("--"):
                raise ValueError(f"{flag} には値が必要です")
        # 同じフラグを二度指定すると、どちらを使うか決められない
        if values[key] is not None:
            raise ValueError(f"{flag} は一度だけ指定してください")
        values[key] = value
        index += 1
    return values


# {"責務":{"parse_args":"コマンドライン引数と環境変数から、Hugging Face 取得の設定を読み取る（トークンは値を持たず、有無だけを返す）"},
#  "処理":["環境の対応（Mapping）を確かめる","引数を _read_flags で読む","repo が必須で形を確かめる",
#          "revision と out_dir の既定値を補い、空や不正な値を拒否する","HF_TOKEN が空でない文字列なら token_set を True にする"],
#  "引数":{"argv":"コマンドライン引数の list か tuple（例: [\"--repo\", \"org/model\"]）",
#          "environ":"環境変数の対応（dict など。HF_TOKEN のみ参照する）"},
#  "戻り値":{"options":"repo・revision・out_dir・token_set（bool）を持つ dict。トークンの値は含まない"},
#  "副作用":{"対象":"なし（environ を読むだけ）"},
#  "エラー":{"ValueError":"引数の形が不正、repo がない・形が違う、revision や out_dir が空、HF_TOKEN が str でない"},
#  "補足":["トークンはコマンドライン引数からは読まない", "トークンの値は戻り値に入れず、有無だけを token_set で返す"]}
def parse_args(argv, environ):
    # 環境変数は HF_TOKEN を取り出せる対応でなければならない
    if not isinstance(environ, Mapping):
        raise ValueError("environ は Mapping である必要があります")
    values = _read_flags(argv)
    repo = values["repo"]
    # 配布元は必須で、Hugging Face の形（組織名/モデル名）に合う必要がある
    if repo is None:
        raise ValueError("--repo は必須です")
    if _REPO_PATTERN.fullmatch(repo) is None:
        raise ValueError("--repo は 組織名/モデル名 の形で指定してください")
    revision = values["revision"]
    # 版の指定は既定値 main を使い、指定時は空や空白・先頭の - を拒否する
    if revision is None:
        revision = _DEFAULT_REVISION
    if revision == "" or any(ch.isspace() for ch in revision) or revision.startswith("-"):
        raise ValueError("--revision は空白や先頭の - を含まない版の名前にしてください")
    out_dir = values["out_dir"]
    # 出力先は既定値 hf_out を使い、指定時は空や NUL を含むものを拒否する
    if out_dir is None:
        out_dir = _DEFAULT_OUT_DIR
    if out_dir == "" or "\x00" in out_dir:
        raise ValueError("--out-dir は空でない、NUL を含まないパスにしてください")
    raw_token = environ.get(_TOKEN_ENV)
    # トークンは文字列でなければ使えないので、型だけを確かめる（値は表示しない）
    if raw_token is not None and not isinstance(raw_token, str):
        raise ValueError("HF_TOKEN は文字列である必要があります")
    token_set = raw_token is not None and raw_token.strip() != ""
    return {"repo": repo, "revision": revision, "out_dir": out_dir, "token_set": token_set}
