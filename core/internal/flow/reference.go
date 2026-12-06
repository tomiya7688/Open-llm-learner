package flow

import (
	"fmt"
)

// 参照値を表すキー（仕様 Flow v1 の §3）。Core は参照の中身を解釈せず、そのまま運ぶ。
const refKey = "$ref"

// {"責務":{"IsRef":"値が参照（{\"$ref\": \"…\"}）であれば、その参照先を返す"},
//
//	"処理":["オブジェクトかを見る","キーが $ref だけで、値が空でない文字列かを見る"],
//	"引数":{"v":"調べる値"},"戻り値":{"target":"参照先の文字列","ok":"参照ならtrue"}}
func IsRef(v any) (string, bool) {
	m, ok := v.(map[string]any)
	if !ok || len(m) != 1 {
		return "", false
	}
	target, ok := m[refKey].(string)
	if !ok || target == "" {
		return "", false
	}
	return target, true
}

// {"責務":{"checkRefs":"値の中の参照の形を確かめる（$refを含むオブジェクトは正しい参照でなければならない）"},
//
//	"処理":["配列は中の値を順に調べる","オブジェクトに $ref があるなら、正しい参照かを見る","それ以外のオブジェクトは中の値を調べる"],
//	"引数":{"v":"調べる値"},"戻り値":{"err":"問題がなければnil"},
//	"エラー":{"error":"$ref を含むのに、参照の形になっていない"}}
func checkRefs(v any) error {
	switch x := v.(type) {
	case []any:
		for _, item := range x {
			if err := checkRefs(item); err != nil {
				return err
			}
		}
	case map[string]any:
		if _, has := x[refKey]; has {
			if _, ok := IsRef(x); !ok {
				return fmt.Errorf("参照の形が不正です（$ref だけを持ち、値は空でない文字列）: %v", x)
			}
			return nil
		}
		for _, item := range x {
			if err := checkRefs(item); err != nil {
				return err
			}
		}
	}
	return nil
}
