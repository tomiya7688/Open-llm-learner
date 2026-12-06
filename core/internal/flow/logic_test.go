package flow

import (
	"context"
	"fmt"
	"testing"
)

// {"責務":{"logicFlow":"論理演算ノード1つを、固定の入力と出力つきのFlowにして作る"},
//
//	"引数":{"node":"ノードのJSON（inputs を含む）"},"戻り値":{"src":"Flowの JSON"}}
func logicFlow(node string) string {
	return fmt.Sprintf(`{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},%s,{"id":"end","type":"end"}],
		"edges":[{"from":"l.value","to":"end.value"}]}`, node)
}

// {"責務":{"TestLogicTruthTables":"and・or・not の真理値表が仕様どおりになることを確かめる"},
//
//	"処理":["固定の入力で全組み合わせを流す","結果の value が論理の結果と一致することを見る"]}
func TestLogicTruthTables(t *testing.T) {
	for _, a := range []bool{false, true} {
		for _, b := range []bool{false, true} {
			for _, c := range []struct {
				typ  string
				want bool
			}{{TypeAnd, a && b}, {TypeOr, a || b}} {
				node := fmt.Sprintf(`{"id":"l","type":"%s","inputs":{"a":%v,"b":%v}}`, c.typ, a, b)
				f, err := Parse([]byte(logicFlow(node)))
				if err != nil {
					t.Fatal(err)
				}
				res, err := f.Run(context.Background(), nil, nil)
				if err != nil {
					t.Fatal(err)
				}
				if res.Output["value"] != c.want {
					t.Errorf("%s(%v,%v) = %v, want %v", c.typ, a, b, res.Output["value"], c.want)
				}
			}
		}
	}
	for _, a := range []bool{false, true} {
		f, err := Parse([]byte(logicFlow(fmt.Sprintf(`{"id":"l","type":"not","inputs":{"a":%v}}`, a))))
		if err != nil {
			t.Fatal(err)
		}
		res, _ := f.Run(context.Background(), nil, nil)
		if res.Output["value"] != !a {
			t.Errorf("not(%v) = %v", a, res.Output["value"])
		}
	}
}

// {"責務":{"TestLogicFromEdges":"エッジから入った値（入力）で論理演算が働くことを確かめる"},
//
//	"処理":["start の入力2つを and の a と b へ流す","両方真の時だけ真になることを見る"]}
func TestLogicFromEdges(t *testing.T) {
	src := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"l","type":"and"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.x","to":"l.a"},{"from":"start.y","to":"l.b"},{"from":"l.value","to":"end.value"}]}`
	f, err := Parse([]byte(src))
	if err != nil {
		t.Fatal(err)
	}
	res, err := f.Run(context.Background(), nil, map[string]any{"x": true, "y": false})
	if err != nil {
		t.Fatal(err)
	}
	if res.Output["value"] != false {
		t.Fatalf("and(true,false) = %v", res.Output["value"])
	}
}

// {"責務":{"TestLogicValidation":"論理演算の入力の名前・必要な入力の不足を検査で拒否することを確かめる"},
//
//	"処理":["not に b を与える・and の a を欠く・and に c を与える、を読ませる","すべて誤りになることを見る"]}
func TestLogicValidation(t *testing.T) {
	bad := []string{
		`{"id":"l","type":"not","inputs":{"b":true,"a":true}}`,
		`{"id":"l","type":"and","inputs":{"b":true}}`,
		`{"id":"l","type":"or","inputs":{"a":true,"b":true,"c":true}}`,
	}
	for _, n := range bad {
		if _, err := Parse([]byte(logicFlow(n))); err == nil {
			t.Errorf("誤りが通りました: %s", n)
		}
	}
}
