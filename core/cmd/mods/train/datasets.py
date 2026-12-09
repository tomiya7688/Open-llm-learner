# テキストの学習データを、ファイルでもフォルダでも同じ形で開く（U231）。
# {"責務":{"module":"フォルダの .txt を相対パスの昇順に改行で連結し、ファイルと同じ読み方（with open）で返す"}}
import io
import os


def open_dataset(path, encoding="utf-8"):
    # {"責務":{"open_dataset":"データのファイルまたはフォルダを、with で読める入力にする"},
    #  "処理":["フォルダなら .txt を再帰的に集め、相対パスの昇順に改行で連結して、メモリ上の入力にする","ファイルならそのまま open する"],
    #  "引数":{"path":"データのファイルまたはフォルダ","encoding":"文字コード（既定 UTF-8）"},
    #  "戻り値":{"file":"読める入力（with で使う）"},
    #  "エラー":"フォルダに .txt が無い時は ValueError。無い・読めないファイルは OSError をそのまま返す"}
    if os.path.isdir(path):
        names = []
        for root, _dirs, files in os.walk(path):
            for name in files:
                if name.endswith(".txt"):
                    names.append(os.path.relpath(os.path.join(root, name), path))
        if not names:
            raise ValueError(f"フォルダに .txt のファイルがありません: {path}")
        parts = []
        for rel in sorted(names, key=lambda r: r.replace(os.sep, "/")):
            with open(os.path.join(path, rel), encoding=encoding) as f:
                parts.append(f.read())
        return io.StringIO("\n".join(parts))
    return open(path, encoding=encoding)
