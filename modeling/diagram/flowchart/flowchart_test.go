package flowchart

import (
	"math"
	"os"
	"strings"
	"testing"
)

func TestFlowchartContrastUsesSRGBAndLaneSurface(t *testing.T) {
	ratio, err := contrastRatio("#888888", "#ffffff")
	if err != nil || math.Abs(ratio-3.5449) > .001 {
		t.Fatalf("got contrast %f, err %v", ratio, err)
	}
	c := colorsFor(Model{Theme: "plain"})
	c.text = "#888888"
	if err := validateContrast(c, false); err == nil || !strings.Contains(err.Error(), "4.5:1") {
		t.Fatalf("accepted insufficient text contrast: %v", err)
	}
	c.text = "#000000"
	c.line, c.laneFill = "#8c8c8c", "#8c8c8c"
	if err := validateContrast(c, false); err != nil {
		t.Fatalf("canvas-only flow failed contrast: %v", err)
	}
	if err := validateContrast(c, true); err == nil || !strings.Contains(err.Error(), "flow over lane") {
		t.Fatalf("accepted invisible swimlane connector: %v", err)
	}
}

func TestFlowchartDisplaysCompleteLongDecision(t *testing.T) {
	const question = "Is the configuration compatible with the target format?"
	raw, err := os.ReadFile("../examples/flowchart-code.json")
	if err != nil {
		t.Fatal(err)
	}
	raw = []byte(strings.Replace(string(raw), "Input valid?", question, 1))
	model, err := Decode(raw)
	if err != nil {
		t.Fatal(err)
	}
	layout, err := arrange(model)
	if err != nil {
		t.Fatal(err)
	}
	svg := string(renderSVG(model, layout))
	for _, line := range []string{"Is the", "configuration", "compatible", "with the", "target", "format?"} {
		if !strings.Contains(svg, ">"+line+"</text>") {
			t.Fatalf("decision line %q is missing from visible text", line)
		}
	}
	if strings.Contains(svg, "…") {
		t.Fatal("decision label was visibly truncated")
	}
	for _, placed := range layout.nodes {
		if placed.node.Label == question && (placed.box.w <= 166 || placed.box.h <= 112) {
			t.Fatalf("decision did not grow to fit: %+v", placed.box)
		}
	}
}

func TestFlowchartFitsWideFourLineDecision(t *testing.T) {
	line := strings.Repeat("W", 13)
	n := Node{Kind: "decision", Label: strings.Join([]string{line, line, line, line}, " ")}
	w, h := shapeSize(n)
	for i := range 4 {
		baseline := (2*i-3)*7 + 4
		extent := max(14-baseline, baseline+4)
		if w*(h-2*extent) < (13*14+16)*h {
			t.Fatalf("line %d crosses the diamond outline in a %dx%d box", i+1, w, h)
		}
	}
}
