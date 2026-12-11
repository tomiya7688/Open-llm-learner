# テキストの学習データを、ファイルでもフォルダでも同じ形で開く（U231）。
# {"責務":{"module":"フォルダの .txt を相対パスの昇順に改行で連結し、ファイルと同じ読み方（with open）で返す"}}
import io
import os

import textinput  # 学習データのフォルダと同じ拡張子・揃えの規則を使う（U282）


def accepted_names(path):
    # {"責務":{"accepted_names":"フォルダの中から、学習に使える拡張子のファイルの相対パスを集める"},
    #  "処理":["os.walk で再帰的に全てのファイルを見る","textinput.accepted_kind が真のファイルだけ、フォルダからの相対パスにする"],
    #  "引数":{"path":"フォルダのパス"},
    #  "戻り値":{"names":"相対パスの一覧（並びは未定。呼び出し側で並べる）"},
    #  "副作用":{"ファイル":"なし（読むだけ）"}}
    names = []
    for root, _dirs, files in os.walk(path):
        for name in files:
            if textinput.accepted_kind(name):
                names.append(os.path.relpath(os.path.join(root, name), path))
    return names


def preflight_folder(path):
    # {"責務":{"preflight_folder":"フォルダのデータを読む前に、存在・フォルダであること・学習に使えるファイルの有無を確かめる"},
    #  "処理":["パスが無ければ、無いと分かる理由付きで拒否する","フォルダでなければ拒否する","学習に使えるファイルが一つも無ければ拒否する","使えるファイルの数を返す"],
    #  "引数":{"path":"データのフォルダのパス"},
    #  "戻り値":{"count":"学習に使えるファイル（.txt・.md・主なコード）の数"},
    #  "副作用":{"ファイル":"なし（読むだけ）"},
    #  "エラー":"無い・フォルダでない・学習に使えるファイルが無い時は ValueError（open_dataset の挙動は変えない）"}
    if not os.path.exists(path):
        raise ValueError(f"フォルダがありません: {path}")
    if not os.path.isdir(path):
        raise ValueError(f"フォルダではありません（ファイルを指定するなら dataset にファイルを指定してください）: {path}")
    count = len(accepted_names(path))
    if count == 0:
        raise ValueError(f"フォルダに学習に使えるファイル（.txt・.md・主なコード）がありません: {path}")
    return count


def open_dataset(path, encoding="utf-8"):
    # {"責務":{"open_dataset":"データのファイルまたはフォルダを、with で読める入力にする"},
    #  "処理":["フォルダなら .txt を再帰的に集め、相対パスの昇順に改行で連結して、メモリ上の入力にする","ファイルならそのまま open する"],
    #  "引数":{"path":"データのファイルまたはフォルダ","encoding":"文字コード（既定 UTF-8）"},
    #  "戻り値":{"file":"読める入力（with で使う）"},
    #  "エラー":"フォルダに使えるファイルが無い、または UTF-8 でない時は ValueError。無い・読めないファイルは OSError をそのまま返す"}
    if os.path.isdir(path):
        names = accepted_names(path)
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
