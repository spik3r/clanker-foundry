package tesserae

import (
	"encoding/json"

	"github.com/spik3r/clanker-foundry/modeling/diagram/dashboard"
)

const viewVersion = "tesserae/view/v1"

type seriesView struct {
	Label  string        `json:"label"`
	Values []json.Number `json:"values"`
}

func chartView(widget dashboard.Widget, dataset dashboard.Dataset) component {
	index := make(map[string]int, len(dataset.Columns))
	for column, field := range dataset.Columns {
		index[field.ID] = column
	}
	result := component{Type: widget.Kind, Title: widget.Title}
	for _, row := range dataset.Rows {
		result.Categories = append(result.Categories, row[index[widget.Category]].String())
	}
	for _, id := range widget.Series {
		column := index[id]
		series := seriesView{Label: dataset.Columns[column].Label}
		for _, row := range dataset.Rows {
			series.Values = append(series.Values, json.Number(row[column].Num))
		}
		result.Series = append(result.Series, series)
	}
	return result
}

// ExportDashboardView projects raw chart data for Tesserae's web renderer.
func ExportDashboardView(raw []byte) ([]byte, error) {
	return exportDashboard(raw, true)
}

// ExportDiagramView projects geometry and labels from a generated diagram.
func ExportDiagramView(nativeSVG []byte) ([]byte, error) {
	title, scene, err := readScene(nativeSVG)
	if err != nil {
		return nil, err
	}
	return encode(page{
		Version: viewVersion, Kind: "dashboard", Title: title,
		Category: "Generated diagram", Footer: "Layout supplied by Foundry.",
		Components: []component{{Type: "diagram", Title: title, Scene: scene}},
	})
}
