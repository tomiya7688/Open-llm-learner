package flow

import (
	"context"
	"encoding/json"
	"reflect"
	"testing"
)

// {"責務":{"TestIsRef":"参照の形（$refだけを持つ空でない文字列）を正しく見分けることを確かめる"},
//
//	"処理":["正しい参照・誤った参照を並べる","参照先と判定が期待どおりかを見る"]}
func TestIsRef(t *testing.T) {
	cases := []struct {
		v    any
		want bool
	}{
		{map[string]any{"$ref": "artifact://a1"}, true},
		{map[string]any{"$ref": ""}, false},
		{map[string]any{"$ref": 1.0}, false},
		{map[string]any{"$ref": "artifact://a1", "extra": 1.0}, false},
		{"artifact://a1", false},
	}
	for _, c := range cases {
		if _, ok := IsRef(c.v); ok != c.want {
			t.Fatalf("%v の判定が違います（want %v）", c.v, c.want)
		}
	}
}

// {"責務":{"TestRefPassesThroughUnchanged":"参照値がFlowの中をそのまま運ばれ、endに届くことを確かめる"},
//
//	"処理":["参照を入力にしてFlowを動かす","endの出力が元の参照と一致することを見る"]}
func TestRefPassesThroughUnchanged(t *testing.T) {
	f, err := Parse([]byte(`{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.model","to":"end.model"}]}`))
	if err != nil {
		t.Fatal(err)
	}
	ref := map[string]any{"$ref": "artifact://example-id"}
	res, err := f.Run(context.Background(), nil, map[string]any{"model": ref})
	if err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(res.Output["model"], ref) {
		t.Fatalf("参照が変わって届きました: %v", res.Output["model"])
	}
}

// {"責務":{"TestValidateRejectsMalformedRef":"固定の入力や比較値にある不正な参照を、検査で拒否することを確かめる"},
//
//	"処理":["空の参照を固定入力に置いたFlowを読む","余分なキーを持つ参照を比較値に置いたFlowを読む","どちらも拒否されることを見る","正しい参照なら通ることを見る"]}
func TestValidateRejectsMalformedRef(t *testing.T) {
	build := func(inputs, compare string) []byte {
		return []byte(`{"format":"open-llm-learner.flow","format_version":"1",
			"nodes":[{"id":"start","type":"start"},
			         {"id":"b","type":"branch","op":"==","compare":` + compare + `,"inputs":` + inputs + `},
			         {"id":"end","type":"end"}],
			"edges":[{"from":"start.x","to":"b.value"},{"from":"b.true","to":"end.x"}]}`)
	}
	var empty, extra json.RawMessage = json.RawMessage(`{"v":{"$ref":""}}`), json.RawMessage(`{"$ref":"a","x":1}`)
	if _, err := Parse(build(string(empty), "null")); err == nil {
		t.Fatal("空の参照を拒否すべきです")
	}
	if _, err := Parse(build(`{}`, string(extra))); err == nil {
		t.Fatal("余分なキーのある参照を拒否すべきです")
	}
	if _, err := Parse(build(`{"v":{"$ref":"artifact://ok"}}`, "null")); err != nil {
		t.Fatalf("正しい参照は通るべきです: %v", err)
	}
}
