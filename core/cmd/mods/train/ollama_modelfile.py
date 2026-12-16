# Ollama に取り込むための Modelfile の文面を作る（U3715）。純粋な関数のみで、Ollama の起動やファイルの書込みはしない。
import math
import re

# パラメータ名として許す形（小文字とアンダースコアのみ）
_PARAM_NAME = re.compile(r"[a-z_]+")
# SYSTEM の複数行の囲みに使う記号
_TRIPLE_QUOTE = '"""'


# {"責務":{"_check_path":"GGUF のパスが空でなく、改行を含まない str であることを確かめる"},
#  "処理":["str か確かめる","前後の空白を除いて空でないか確かめる","改行（\\r・\\n）を含まないか確かめる"],
#  "引数":{"gguf_path":"GGUF ファイルのパス"},"戻り値":{"path":"確かめたパス（前後の空白を除く）"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"str でない、空、または改行を含む"},
#  "補足":["改行を含むと Modelfile の次の行として読まれ、命令が壊れるため拒否する"]}
def _check_path(gguf_path):
    # パスは文字列でなければならない
    if not isinstance(gguf_path, str):
        raise ValueError("gguf_path は str である必要があります")
    # 改行を含むパスは Modelfile の行を壊すので拒否する
    if "\n" in gguf_path or "\r" in gguf_path:
        raise ValueError("gguf_path に改行を含めることはできません")
    path = gguf_path.strip()
    # 空のパスは FROM の指定にならない
    if not path:
        raise ValueError("gguf_path は空にできません")
    return path


# {"責務":{"_format_value":"パラメータの値を Modelfile の書き方（数は素のまま、文字列は引用符で囲む）に変える"},
#  "処理":["bool でないか確かめる","int なら文字列にする","float なら有限かを確かめて文字列にする",
#          "str なら改行を含まないか確かめ、\\ と \" を書き直して引用符で囲む","それ以外は拒否する"],
#  "引数":{"name":"パラメータ名（エラー文用）","value":"パラメータの値（str・int・float）"},
#  "戻り値":{"text":"Modelfile に書く値の文字列"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"bool、NaN や無限大、改行を含む文字列、その他の型"}}
def _format_value(name, value):
    # bool は数として扱わず拒否する
    if isinstance(value, bool):
        raise ValueError(f"{name} の値は bool にできません")
    # 整数はそのまま書く
    if isinstance(value, int):
        return str(value)
    # 小数は有限の値だけ書く
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"{name} の値は有限の数である必要があります")
        return repr(value)
    # 文字列は改行を含まず、引用符で囲んで書く
    if isinstance(value, str):
        if "\n" in value or "\r" in value:
            raise ValueError(f"{name} の値に改行を含めることはできません")
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    raise ValueError(f"{name} の値は str・int・float のいずれかである必要があります")


# {"責務":{"modelfile_text":"GGUF のパスと任意の SYSTEM・PARAMETER から Ollama の Modelfile の文面を作る"},
#  "処理":["パスを確かめる","system_prompt があれば str か確かめて SYSTEM の行を作る",
#          "parameters があれば dict か確かめ、名前の形と値を確かめて PARAMETER の行を作る",
#          "FROM・SYSTEM・PARAMETER の順に行を並べ、末尾に改行を付けて返す"],
#  "引数":{"gguf_path":"GGUF ファイルのパス（改行を含まない）",
#          "system_prompt":"任意の SYSTEM の文（str、省略可）",
#          "parameters":"任意のパラメータの dict（名前は ^[a-z_]+$、値は str・int・float）"},
#  "戻り値":{"text":"Modelfile の文面（末尾に改行あり）"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"パスが不正、SYSTEM が str でない、SYSTEM に三連引用符を含む、パラメータの名前・値が不正"},
#  "補足":["SYSTEM は三連引用符で囲み、改行を含めても 1 つの命令として書く","パラメータは dict の順に書く"]}
def modelfile_text(gguf_path, system_prompt=None, parameters=None):
    path = _check_path(gguf_path)
    lines = [f"FROM {path}"]
    # SYSTEM は任意。指定された時だけ書く
    if system_prompt is not None:
        if not isinstance(system_prompt, str):
            raise ValueError("system_prompt は str である必要があります")
        # 三連引用符を含むと囲みが途中で閉じるので拒否する
        if _TRIPLE_QUOTE in system_prompt:
            raise ValueError('system_prompt に """ を含めることはできません')
        lines.append(f"SYSTEM {_TRIPLE_QUOTE}{system_prompt}{_TRIPLE_QUOTE}")
    # パラメータは任意。指定された時だけ書く
    if parameters is not None:
        if not isinstance(parameters, dict):
            raise ValueError("parameters は dict である必要があります")
        for name, value in parameters.items():
            # 名前は小文字とアンダースコアのみ（全体一致で確かめる）
            if not isinstance(name, str) or _PARAM_NAME.fullmatch(name) is None:
                raise ValueError(f"パラメータ名 {name!r} は ^[a-z_]+$ に一致する必要があります")
            lines.append(f"PARAMETER {name} {_format_value(name, value)}")
    return "\n".join(lines) + "\n"


# Modelfile の命令のうち、この検査で既知として扱うもの（Ollama の文法の範囲）
_KNOWN_COMMANDS = ("FROM", "PARAMETER", "TEMPLATE", "SYSTEM")


# {"責務":{"_find_closing_quote":"一行の文字列の中で、エスケープされていない閉じの \" の位置を探す"},
#  "処理":["開始位置から 1 文字ずつ読む","\\ があれば次の 1 文字を読み飛ばす","\" が見つかったらその位置を返す"],
#  "引数":{"text":"検査する一行の文字列","start":"探し始める位置（開き引用符の次）"},
#  "戻り値":{"index":"閉じ引用符の位置、無ければ -1"},
#  "副作用":{"対象":"なし"},"エラー":"なし",
#  "補足":["\\\" は引用符の一部として読み飛ばす"]}
def _find_closing_quote(text, start):
    index = start
    while index < len(text):
        ch = text[index]
        # エスケープの次の文字は引用符として数えない
        if ch == "\\":
            index += 2
            continue
        if ch == '"':
            return index
        index += 1
    return -1


# {"責務":{"check_modelfile":"Modelfile の文面を行ごとに読み、FROM の有無・未知の命令・引用符の閉じ忘れを検査する（Ollama は使わない）"},
#  "処理":["文字列か確かめる","空行と # で始まる行を読み飛ばす","命令名を大文字にして既知の命令か確かめる",
#          "FROM は値（パス）が空でないか確かめ、有ればあるものとして記録する",
#          "引数（PARAMETER は名前の次の部分）が \"\"\" で始まれば、同じ行か後の行で閉じているか確かめる",
#          "引数が \" で始まれば、同じ行で閉じているか確かめる","最後に FROM が一つも無いか確かめる"],
#  "引数":{"text":"Modelfile の文面（改行区切り）"},
#  "戻り値":{"errors":"見つかった誤りの説明文の list。空の list は検査に通ったことを表す"},
#  "副作用":{"対象":"なし"},
#  "エラー":{"ValueError":"text が str でない時"},
#  "補足":["誤りは行番号つきの文で返し、例外にはしない","SYSTEM と TEMPLATE の \"\"\" は複数行にまたがってよい"]}
def check_modelfile(text):
    if not isinstance(text, str):
        raise ValueError("text は str である必要があります")
    errors = []
    lines = text.split("\n")
    seen_from = False
    index = 0
    while index < len(lines):
        line_no = index + 1
        raw = lines[index].strip()
        index += 1
        # 空行と # の注釈行は命令ではないので読み飛ばす
        if raw == "" or raw.startswith("#"):
            continue
        parts = raw.split(None, 1)
        command = parts[0].upper()
        value = parts[1] if len(parts) > 1 else ""
        # 知らない命令は Ollama が読めないので誤りにする
        if command not in _KNOWN_COMMANDS:
            errors.append(f"{line_no}行目: 未知の命令 {parts[0]} です")
            continue
        if command == "FROM":
            # FROM はパスが無いと基になるモデルが決まらない
            if value == "":
                errors.append(f"{line_no}行目: FROM にパスがありません")
            else:
                seen_from = True
            continue
        # PARAMETER は名前の次の部分が値なので、名前を除いた部分を引用符の検査の対象にする
        argument = value
        if command == "PARAMETER":
            name_and_rest = value.split(None, 1)
            argument = name_and_rest[1] if len(name_and_rest) > 1 else ""
        # 三連引用符は複数行にまたがるので、閉じが現れるまで読み進める
        if argument.startswith('"""'):
            if '"""' in argument[3:]:
                continue
            closed = False
            while index < len(lines):
                if '"""' in lines[index]:
                    closed = True
                    index += 1
                    break
                index += 1
            if not closed:
                errors.append(f"{line_no}行目: \"\"\" が閉じていません")
            continue
        # 一重の引用符は同じ行で閉じている必要がある
        if argument.startswith('"') and _find_closing_quote(argument, 1) < 0:
            errors.append(f"{line_no}行目: 引用符が閉じていません")
    # FROM が一つも無い Modelfile は Ollama が登録できない
    if not seen_from and not any("FROM" in e and "パスがありません" in e for e in errors):
        errors.insert(0, "FROM の行がありません")
    return errors
