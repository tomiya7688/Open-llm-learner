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
