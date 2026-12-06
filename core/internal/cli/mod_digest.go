package cli

import (
	"fmt"
	"io"

	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"ModDigest":"MODパッケージのフォルダの要約を表示する（project.json の digest に書く値）"},
//
//	"処理":["project.PackageDigest で要約を作る","要約を1行で出す"],
//	"引数":{"dir":"MODパッケージのフォルダ","stdout":"出力先"},
//	"エラー":{"error":"フォルダが読めない・対象外のファイルがある"},
//	"補足":"出した値を project.json の mods[].digest に書くと、次の起動から照合される"}
func ModDigest(dir string, stdout io.Writer) error {
	d, err := project.PackageDigest(dir)
	if err != nil {
		return err
	}
	_, err = fmt.Fprintln(stdout, d)
	return err
}
