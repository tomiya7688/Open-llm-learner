# 判断: 『数字.数字.数字』の形だけを許し、先頭ゼロは整数として扱う。前後の空白・『v』付き・区切りの過不足は ValueError にする
# バージョン文字列（『1.2.3』の形）を、指定した区分で一つ上げる純粋関数の試験対象。外部への通信・ファイル操作は行わない。
# {"責務":{"module":"バージョン文字列を区分（major・minor・patch）で一つ上げる"},
#  "処理":["バージョンと区分の型を確かめる","バージョンが『数字.数字.数字』の形か確かめる","区分が既知の三つのどれか確かめる","区分に応じて番号を上げ、下の番号を 0 に戻す"],
#  "補足":"major は『2.0.0』、minor は『1.3.0』、patch は『1.2.4』の形になる。"}
import re

# 『数字.数字.数字』の形（前後の空白は許さない）
_VERSION_PATTERN = re.compile(r"([0-9]+)\.([0-9]+)\.([0-9]+)")
# 受け付ける区分の一覧
_PARTS = ("major", "minor", "patch")


# {"責務":{"bump_version":"バージョン文字列を指定した区分で一つ上げた文字列を返す"},
#  "処理":["引数の型が文字列か確かめる","バージョンが『数字.数字.数字』の形か確かめる","区分が major・minor・patch のどれか確かめる","区分に応じて番号を上げ、下の番号を 0 に戻す"],
#  "引数":{"version":"『1.2.3』の形の文字列","part":"上げる区分（\"major\"・\"minor\"・\"patch\"）"},
#  "戻り値":{"str":"上げた後のバージョン文字列（例: 『2.0.0』）"},
#  "エラー":"形が不正、または区分が未知の時は ValueError。引数が文字列でない時は TypeError"}
def bump_version(version: str, part: str) -> str:
    # 型が違う値は推測せず拒否する
    if not isinstance(version, str) or not isinstance(part, str):
        raise TypeError("version と part は文字列で指定してください")
    # fullmatch で前後の余分な文字（改行や空白を含む）も拒否する
    match = _VERSION_PATTERN.fullmatch(version)
    if match is None:
        raise ValueError("version は『数字.数字.数字』の形で指定してください")
    if part not in _PARTS:
        raise ValueError("part は major・minor・patch のいずれかにしてください")
    # 数字の部分を整数にして、区分に応じて上げる
    major, minor, patch = (int(number) for number in match.groups())
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"
