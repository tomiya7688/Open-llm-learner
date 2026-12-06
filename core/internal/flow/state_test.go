package flow

import (
	"context"
	"strings"
	"testing"
)

// {"責務":{"TestSetThenGetWithAfter":"setで保存した値を、afterで順序を決めたgetが読めることを確かめる"},
//
//	"処理":["setで入力の値を状態に保存する","afterで後に置いたgetがその値を読み、endへ届くことを見る"]}
func TestSetThenGetWithAfter(t *testing.T) {
	f, err := Parse([]byte(`{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"save","type":"set","key":"answer"},
		         {"id":"load","type":"get","key":"answer","after":["save"]},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.x","to":"save.value"},{"from":"load.value","to":"end.value"}]}`))
	if err != nil {
		t.Fatal(err)
	}
	res, err := f.Run(context.Background(), nil, map[string]any{"x": "abc"})
	if err != nil {
		t.Fatal(err)
	}
	if res.Output["value"] != "abc" {
		t.Fatalf("getの結果が違います: %v", res.Output)
	}
}

// {"責務":{"TestGetWithoutSetFails":"保存されていない状態を読むと、誤りになることを確かめる"},
//
//	"処理":["setの無いFlowでgetを実行する","状態がないという誤りになることを見る"]}
func TestGetWithoutSetFails(t *testing.T) {
	f, err := Parse([]byte(`{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"load","type":"get","key":"missing"},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"load.value","to":"end.value"}]}`))
	if err != nil {
		t.Fatal(err)
	}
	_, err = f.Run(context.Background(), nil, nil)
	if err == nil || !strings.Contains(err.Error(), "missing") {
		t.Fatalf("状態が無い誤りを期待しました: %v", err)
	}
}

// {"責務":{"TestSetAndGetRequireKey":"setとgetは key が無いと検査で拒否されることを確かめる"},
//
//	"処理":["keyの無いsetとgetを読む","どちらも誤りになることを見る"]}
func TestSetAndGetRequireKey(t *testing.T) {
	for _, typ := range []string{"set", "get"} {
		_, err := Parse([]byte(`{"format":"open-llm-learner.flow","format_version":"1",
			"nodes":[{"id":"start","type":"start"},{"id":"n","type":"` + typ + `"},{"id":"end","type":"end"}],
			"edges":[]}`))
		if err == nil {
			t.Fatalf("%s に key が無いのに通りました", typ)
		}
	}
}

// {"責務":{"TestLoopBodyDoesNotSeeOuterState":"loopの本体は外側の状態を読めないことを確かめる（状態は実行ごと）"},
//
//	"処理":["外でsetした値を、loop本体のgetで読もうとする","本体が誤りになり、loopも失敗することを見る"]}
func TestLoopBodyDoesNotSeeOuterState(t *testing.T) {
	f, err := Parse([]byte(`{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"save","type":"set","key":"outer"},
		         {"id":"lp","type":"loop","max_iterations":1,"until":{"key":"value","op":"exists"},
		          "body":{"format":"open-llm-learner.flow","format_version":"1",
		            "nodes":[{"id":"bstart","type":"start"},{"id":"bget","type":"get","key":"outer"},{"id":"bend","type":"end"}],
		            "edges":[{"from":"bget.value","to":"bend.value"}]}},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.x","to":"save.value"},{"from":"save.value","to":"lp.value"},{"from":"lp.value","to":"end.value"}]}`))
	if err != nil {
		t.Fatal(err)
	}
	if _, err := f.Run(context.Background(), nil, map[string]any{"x": 1}); err == nil {
		t.Fatal("loop本体が外側の状態を読めてしまっています")
	}
}
