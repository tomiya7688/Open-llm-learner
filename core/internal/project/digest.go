package project

import (
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"sort"
	"strings"
)

// {"責務":{"digestPrefix":"ダイジェストの算出方法の名前（sha256 だけを扱う）"}}
const digestPrefix = "sha256:"

// {"責務":{"PackageDigest":"MODパッケージのフォルダから、内容の要約（sha256:で始まる文字列）を作る"},
//
//	"処理":["フォルダ内の通常ファイルを相対パスの順に並べる","各ファイルの内容の sha256 を、「パス＋NUL＋ハッシュ＋改行」の行にする","行を全部つなぎ、その sha256 を返す",
//	  "シンボリックリンクとフォルダ以外の特殊ファイルは誤りにする（指す先が変わると要約が変わるため）"],
//	"引数":{"dir":"MODパッケージのフォルダ"},
//	"戻り値":{"digest":"sha256:で始まる要約","err":"読めないファイルや、対象外のファイルがある時の誤り"},
//	"補足":"docs/mod-package-v1.md の「パッケージの要約」に定める計算規則と同じ。並びと内容だけで決まるので、同じ内容なら同じ要約になる"}
func PackageDigest(dir string) (string, error) {
	var lines []string
	err := filepath.WalkDir(dir, func(path string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if d.IsDir() {
			return nil
		}
		if !d.Type().IsRegular() {
			return fmt.Errorf("%s: 通常のファイルではないため要約に含められません（シンボリックリンクなど）", path)
		}
		rel, err := filepath.Rel(dir, path)
		if err != nil {
			return err
		}
		h, err := hashFile(path)
		if err != nil {
			return err
		}
		lines = append(lines, filepath.ToSlash(rel)+"\x00"+h+"\n")
		return nil
	})
	if err != nil {
		return "", err
	}
	sort.Strings(lines)
	sum := sha256.New()
	for _, l := range lines {
		sum.Write([]byte(l))
	}
	return digestPrefix + hex.EncodeToString(sum.Sum(nil)), nil
}

// {"責務":{"hashFile":"1つのファイルの内容の sha256 を16進で返す"},
//
//	"引数":{"path":"ファイルの場所"},"戻り値":{"hex":"sha256の16進","err":"読めない時の誤り"}}
func hashFile(path string) (string, error) {
	f, err := os.Open(path)
	if err != nil {
		return "", err
	}
	defer f.Close()
	h := sha256.New()
	if _, err := io.Copy(h, f); err != nil {
		return "", err
	}
	return hex.EncodeToString(h.Sum(nil)), nil
}

// {"責務":{"CheckDigest":"宣言された要約と、実際のパッケージの要約を照合する"},
//
//	"処理":["宣言が空なら何もしない","sha256:以外の宣言は、対応していない誤りにする","実際の要約と宣言が違えば、再現性・整合性の誤りを返す"],
//	"引数":{"id":"MODのid（誤りの表示用）","declared":"project.json の digest","dir":"MODパッケージのフォルダ"},
//	"エラー":{"error":"宣言と違う・対応していない算出方法・読めない"}}
func CheckDigest(id, declared, dir string) error {
	if declared == "" {
		return nil
	}
	if !strings.HasPrefix(declared, digestPrefix) {
		return fmt.Errorf("MOD %q の digest %q は対応していない算出方法です（sha256 だけ対応）", id, declared)
	}
	actual, err := PackageDigest(dir)
	if err != nil {
		return fmt.Errorf("MOD %q の要約を作れません: %w", id, err)
	}
	if actual != declared {
		return fmt.Errorf("MOD %q の要約が一致しません（宣言 %s、実際 %s）。別のパッケージに差し替えられた可能性があります", id, declared, actual)
	}
	return nil
}
