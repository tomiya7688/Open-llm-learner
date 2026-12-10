# テキストの学習データを、ファイルでもフォルダでも同じ形で開く（U231）。
# {"責務":{"module":"フォルダの .txt を相対パスの昇順に改行で連結し、ファイルと同じ読み方（with open）で返す"}}
import io
import os

import textinput  # 学習データのフォルダと同じ拡張子・揃えの規則を使う（U282）


def open_dataset(path, encoding="utf-8"):
    # {"責務":{"open_dataset":"データのファイルまたはフォルダを、with で読める入力にする"},
    #  "処理":["フォルダなら .txt を再帰的に集め、相対パスの昇順に改行で連結して、メモリ上の入力にする","ファイルならそのまま open する"],
    #  "引数":{"path":"データのファイルまたはフォルダ","encoding":"文字コード（既定 UTF-8）"},
    #  "戻り値":{"file":"読める入力（with で使う）"},
    #  "エラー":"フォルダに使えるファイルが無い、または UTF-8 でない時は ValueError。無い・読めないファイルは OSError をそのまま返す"}
    if os.path.isdir(path):
        names = []
        for root, _dirs, files in os.walk(path):
            for name in files:
                if textinput.accepted_kind(name):
                    names.append(os.path.relpath(os.path.join(root, name), path))
        if not names:
            raise ValueError(f"フォルダに学習に使えるファイル（.txt・.md・主なコード）がありません: {path}")
        parts = []
        for rel in sorted(names, key=lambda r: r.replace(os.sep, "/")):
            with open(os.path.join(path, rel), "rb") as f:
                raw = f.read()
            # 文字コードは UTF-8 だけ（引数の encoding は、ファイル指定の時だけ使う）
            try:
                data = textinput.normalize(raw, textinput.accepted_kind(rel))
            except UnicodeDecodeError as e:
                raise ValueError(f"UTF-8 でないファイルがあります: {rel}") from e
            parts.append(data.decode("utf-8"))
        return io.StringIO("\n".join(parts))
    return open(path, encoding=encoding)
