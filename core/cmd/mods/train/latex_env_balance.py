#!/usr/bin/env python3
# LaTeX の \begin{環境名} と \end{環境名} の対応を検査する純粋な関数。外部接続・ファイル入出力は行わない。
# 判断: 行内の % から行末まではコメントとして無視し、対応は出現順に後入れ先出しで判定する。
# {"責務":{"module":"LaTeX の環境の begin と end の対応を検査する"},"補足":["判定名は balanced・unclosed・mismatch の三つ"]}
import re

# 判断: \begin と \end に続く環境名を取り出す正規表現（中かっこの中は環境名）
_ENV_PATTERN = re.compile(r"\\(begin|end)\{([^{}]*)\}")
# 判断: 直前が \ でない % から行末までをコメントとみなす（改行は含めない）
_COMMENT_PATTERN = re.compile(r"(?<!\\)%.*")


# {"責務":{"latex_env_balance":"環境の begin と end の対応を検査し、最初の不一致と未終了の環境を返す"},"処理":["文字列でない時は ValueError にする","コメントの文字を同じ長さの空白に置き換え、位置を保つ","begin を積み、end は直前の環境名と一致するか確かめる","不一致や対応のない end は mismatch として最初の位置を返す","最後まで積みが残れば unclosed として未終了の環境名を返す"],"引数":{"text":"検査する LaTeX の文字列"},"戻り値":{"判定":"balanced・unclosed・mismatch のいずれか","最初の不一致":"None か、位置・環境名・理由を持つ辞書","未終了の環境":"閉じていない環境名の列（外側から順）","文言":"判定の説明（日本語）"},"副作用":{},"エラー":{"ValueError":"text が文字列でない時"},"補足":["空の文字列は balanced になる"]}
def latex_env_balance(text):
    # 入力が文字列かを先に確かめる
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")
    # コメントを空白に置き換えて、元の位置を変えずに環境の記述だけを残す
    masked = _COMMENT_PATTERN.sub(lambda m: " " * len(m.group(0)), text)
    # 開いている環境を (環境名, 位置) の積みで管理する
    stack = []
    for match in _ENV_PATTERN.finditer(masked):
        kind, name = match.group(1), match.group(2)
        if kind == "begin":
            stack.append((name, match.start()))
            continue
        # end の時は、対応する begin が無い場合を不一致として返す
        if not stack:
            return _mismatch(match.start(), name, "対応する begin がない end です")
        open_name, _ = stack[-1]
        # 直前に開いた環境と名前が違えば、その時点で不一致として返す
        if open_name != name:
            reason = f"\\begin{{{open_name}}} が閉じる前に \\end{{{name}}} が現れました"
            return _mismatch(match.start(), name, reason)
        stack.pop()
    # 積みが残っていれば、閉じていない環境として返す
    if stack:
        return {
            "判定": "unclosed",
            "最初の不一致": None,
            "未終了の環境": [name for name, _ in stack],
            "文言": "閉じていない環境があります",
        }
    return {
        "判定": "balanced",
        "最初の不一致": None,
        "未終了の環境": [],
        "文言": "環境の対応は正しいです",
    }


# {"責務":{"_mismatch":"不一致の結果の辞書を組み立てる"},"処理":["位置・環境名・理由を不一致の辞書にまとめる","判定を mismatch にして返す"],"引数":{"position":"不一致の文字位置","name":"不一致の end の環境名","reason":"不一致の理由"},"戻り値":{"辞書":"判定と不一致の内容"},"副作用":{},"エラー":{},"補足":["内部用の関数で、利用者は直接呼ばない"]}
def _mismatch(position, name, reason):
    # 不一致の位置と環境名と理由を一つの辞書にまとめる
    return {
        "判定": "mismatch",
        "最初の不一致": {"位置": position, "環境名": name, "理由": reason},
        "未終了の環境": [],
        "文言": "環境の対応が壊れています",
    }
