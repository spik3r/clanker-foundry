package tesserae_test

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"

	"github.com/spik3r/clanker-foundry/modeling/diagram"
	"github.com/spik3r/clanker-foundry/modeling/diagram/tesserae"
)

type visualPage struct {
	Version    string
	RowSizes   []int
	Components []struct {
		Type       string
		Categories []string
		Series     []struct {
			Label  string
			Values []json.Number
		}
		Scene *struct {
			ViewBox  string
			Elements []json.RawMessage
			Styles   []json.RawMessage
		}
	}
}

func readFixture(t *testing.T, path string) []byte {
	t.Helper()
	raw, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	return raw
}

func TestChartViewKeepsDataAndReadingOrder(t *testing.T) {
	raw := readFixture(t, "../examples/ops-dashboard.json")
	if output, err := tesserae.Export(raw); err == nil || output != nil {
		t.Fatal("legacy export must refuse chart widgets")
	}
	output, err := tesserae.ExportDashboardView(raw)
	if err != nil {
		t.Fatal(err)
	}
	var got visualPage
	if err := json.Unmarshal(output, &got); err != nil {
		t.Fatal(err)
	}
	if got.Version != "tesserae/view/v1" || len(got.Components) != 4 || len(got.RowSizes) != 3 || got.RowSizes[1] != 2 {
		t.Fatalf("lost chart layout: %s", output)
	}
	bar, line := got.Components[1], got.Components[2]
	if bar.Type != "bar" || line.Type != "line" || bar.Categories[0] != "Mon" ||
		bar.Series[0].Label != "Placed" || bar.Series[0].Values[0] != "120" || line.Series[0].Values[6] != "110" {
		t.Fatalf("lost chart values or series order: %s", output)
	}
	again, err := tesserae.ExportDashboardView(raw)
	if err != nil || !bytes.Equal(output, again) {
		t.Fatal("view output is not deterministic", err)
	}
}

func TestViewSupportsAllGeneratedDiagramFamilies(t *testing.T) {
	paths := []string{
		"../examples/flowchart-basic.json",
		"../examples/flowchart-swimlane.json",
		"../examples/flowchart-workflow.json",
		"../examples/flowchart-code.json",
		"../examples/order.json",
		"../examples/rework.json",
		"../examples/parallel.json",
		"../examples/checkout-sequence.json",
		"../examples/orders-class.json",
		"../../../templates/diagrams/architecture.json",
	}
	for _, path := range paths {
		t.Run(filepath.Base(path), func(t *testing.T) {
			bundle, err := diagram.Build(readFixture(t, path))
			if err != nil {
				t.Fatal(err)
			}
			output, err := tesserae.ExportDiagramView(bundle.Files["diagram.svg"])
			if err != nil {
				t.Fatal(err)
			}
			var got visualPage
			if err := json.Unmarshal(output, &got); err != nil {
				t.Fatal(err)
			}
			if len(got.Components) != 1 || got.Components[0].Type != "diagram" {
				t.Fatalf("missing diagram component: %s", output)
			}
			scene := got.Components[0].Scene
			if scene == nil || scene.ViewBox == "" || len(scene.Elements) == 0 || len(scene.Styles) == 0 {
				t.Fatal("diagram geometry or style was lost")
			}
		})
	}
}

func TestVisualStatPreservesAuthoredDecimal(t *testing.T) {
	raw := readFixture(t, "../examples/minimal-dashboard.json")
	var model map[string]json.RawMessage
	if err := json.Unmarshal(raw, &model); err != nil {
		t.Fatal(err)
	}
	model["widgets"] = json.RawMessage(`[{"id":"ratio","kind":"stat","label":"Ratio","value":"1.00"}]`)
	model["layout"] = json.RawMessage(`[["ratio"]]`)
	raw, err := json.Marshal(model)
	if err != nil {
		t.Fatal(err)
	}
	visual, err := tesserae.ExportDashboardView(raw)
	if err != nil || !bytes.Contains(visual, []byte(`"type":"display-stat","title":"Ratio","display":"1.00"`)) {
		t.Fatalf("visual stat lost its authored format: %s (%v)", visual, err)
	}
	legacy, err := tesserae.Export(raw)
	if err != nil || !bytes.Contains(legacy, []byte(`"type":"metric","title":"Ratio","value":1`)) {
		t.Fatalf("legacy stat lost canonical numeric formatting: %s (%v)", legacy, err)
	}
}
