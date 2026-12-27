package class

import (
	"bytes"
	"encoding/xml"
	"fmt"
	"reflect"
	"strings"
	"testing"

	"github.com/spik3r/clanker-foundry/modeling/diagram/contract"
	"github.com/spik3r/clanker-foundry/modeling/diagram/internal/svgcheck"
)

const greenhouseModel = `{
  "formatVersion":"diagram-json/v1",
  "profileVersion":"class-diagram/v1",
  "id":"Greenhouse",
  "title":"Fictional greenhouse inventory",
  "classes":[
    {"id":"Garden","name":"Garden","kind":"class"},
    {"id":"Plot","name":"Planting plot","kind":"class"},
    {"id":"Ledger","name":"Seed ledger","kind":"class"},
    {"id":"Audited","name":"Audited","kind":"interface"}
  ],
  "relations":[
    {"id":"Owns","kind":"composition","from":"Garden","to":"Plot","label":"owns","fromLabel":"1","toLabel":"0..*"},
    {"id":"Reads","kind":"dependency","from":"Plot","to":"Ledger","label":"reads"},
    {"id":"Assures","kind":"realization","from":"Garden","to":"Audited","label":"assures"}
  ]
}`

type visibleClassDiagram struct {
	Style  string                `xml:"style"`
	Groups []visibleDiagramGroup `xml:"g"`
}

type visibleDiagramGroup struct {
	ID   string `xml:"data-id,attr"`
	Rect *struct {
		X      int `xml:"x,attr"`
		Y      int `xml:"y,attr"`
		Width  int `xml:"width,attr"`
		Height int `xml:"height,attr"`
	} `xml:"rect"`
	Paths []struct {
		Class string `xml:"class,attr"`
		D     string `xml:"d,attr"`
	} `xml:"path"`
	Text []struct {
		Role string `xml:"data-kind,attr"`
		Text string `xml:",chardata"`
	} `xml:"text"`
}

func visibleStyle(style, classes, property string) string {
	for _, class := range strings.Fields(classes) {
		_, block, found := strings.Cut(style, "."+class+"{")
		if !found {
			continue
		}
		block, _, _ = strings.Cut(block, "}")
		for _, declaration := range strings.Split(block, ";") {
			key, value, _ := strings.Cut(declaration, ":")
			if strings.TrimSpace(key) == property {
				return strings.TrimSpace(value)
			}
		}
	}
	return ""
}

func decorationPoints(d string) ([][2]int, bool, error) {
	d = strings.TrimSpace(d)
	closed := strings.HasSuffix(d, "z") || strings.HasSuffix(d, "Z")
	if closed {
		d = d[:len(d)-1]
	}
	points, err := svgcheck.Points(d)
	return points, closed, err
}

// The expected relations below are literal observations from the greenhouse
// design. Group IDs locate the artwork. Neither routing points nor marker
// roles come from SVG data annotations or the renderer's layout helpers.
func checkGreenhouseRelations(svg []byte) error {
	var diagram visibleClassDiagram
	if err := xml.Unmarshal(svg, &diagram); err != nil {
		return err
	}
	boxes := map[string]svgcheck.Rect{}
	relations := map[string]visibleDiagramGroup{}
	for _, group := range diagram.Groups {
		if len(group.Paths) != 0 {
			relations[group.ID] = group
		}
		if rect := group.Rect; rect != nil {
			boxes[group.ID] = svgcheck.Rect{X: rect.X, Y: rect.Y, W: rect.Width, H: rect.Height}
		}
	}

	for _, want := range []struct {
		id, from, to  string
		dashed, start bool
		shape         string
		labels        map[string]string
	}{
		{"Owns", "Garden", "Plot", false, true, "filled diamond", map[string]string{"label": "owns", "fromLabel": "1", "toLabel": "0..*"}},
		{"Reads", "Plot", "Ledger", true, false, "open arrow", map[string]string{"label": "reads"}},
		{"Assures", "Garden", "Audited", true, false, "hollow triangle", map[string]string{"label": "assures"}},
	} {
		group := relations[want.id]
		if len(group.Paths) != 2 {
			return fmt.Errorf("%s: expected one visible route and one end decoration", want.id)
		}
		route, err := svgcheck.Points(group.Paths[0].D)
		if err != nil || len(route) < 2 {
			return fmt.Errorf("%s: invalid visible route", want.id)
		}
		first, last := route[0], route[len(route)-1]
		from, fromOK := boxes[want.from]
		to, toOK := boxes[want.to]
		fromTop, fromBottom := onBorder(first, from)
		toTop, toBottom := onBorder(last, to)
		if !fromOK || !toOK || !(fromTop || fromBottom) || !(toTop || toBottom) {
			return fmt.Errorf("%s: visible route does not join %s to %s", want.id, want.from, want.to)
		}
		dash := visibleStyle(diagram.Style, group.Paths[0].Class, "stroke-dasharray")
		if (dash != "" && dash != "none") != want.dashed {
			return fmt.Errorf("%s: wrong visible line style", want.id)
		}
		tip, next := last, route[len(route)-2]
		if want.start {
			tip, next = first, route[1]
		}
		vertices, closed, err := decorationPoints(group.Paths[1].D)
		if err != nil {
			return fmt.Errorf("%s: invalid visible end decoration: %w", want.id, err)
		}
		fill := visibleStyle(diagram.Style, group.Paths[1].Class, "fill")
		background := visibleStyle(diagram.Style, "bg", "fill")
		switch want.shape {
		case "filled diamond":
			if !closed || len(vertices) != 4 || fill == "" || fill == "none" || fill == background {
				return fmt.Errorf("%s: missing visible filled diamond", want.id)
			}
		case "hollow triangle":
			if !closed || len(vertices) != 3 || background == "" || fill != background {
				return fmt.Errorf("%s: missing visible hollow triangle", want.id)
			}
		case "open arrow":
			if closed || len(vertices) != 3 || fill != "none" || vertices[1] != tip {
				return fmt.Errorf("%s: open arrow has the wrong visible endpoint or shape", want.id)
			}
		}
		tips := 0
		for _, p := range vertices {
			if p == tip {
				tips++
				continue
			}
			// All other vertices extend away from the class border along the route.
			if (p[0]-tip[0])*(next[0]-tip[0])+(p[1]-tip[1])*(next[1]-tip[1]) <= 0 {
				return fmt.Errorf("%s: decoration has the wrong visible endpoint or orientation", want.id)
			}
		}
		if tips != 1 {
			return fmt.Errorf("%s: decoration has the wrong visible endpoint", want.id)
		}
		labels := map[string]string{}
		for _, label := range group.Text {
			labels[label.Role] = label.Text
		}
		if len(group.Text) != len(want.labels) || !reflect.DeepEqual(labels, want.labels) {
			return fmt.Errorf("%s: visible labels %v, want %v", want.id, labels, want.labels)
		}
	}
	return nil
}

func moveDecorationToOppositeEnd(t *testing.T, svg []byte, id string, fromStart bool) []byte {
	t.Helper()
	var diagram visibleClassDiagram
	if err := xml.Unmarshal(svg, &diagram); err != nil {
		t.Fatal(err)
	}
	for _, group := range diagram.Groups {
		if group.ID != id {
			continue
		}
		if len(group.Paths) != 2 {
			t.Fatalf("%s: expected a route and an end decoration", id)
		}
		route, err := svgcheck.Points(group.Paths[0].D)
		if err != nil || len(route) < 2 {
			t.Fatalf("%s: invalid route", id)
		}
		src, dst := route[len(route)-1], route[0]
		if fromStart {
			src, dst = dst, src
		}
		d := group.Paths[1].D
		vertices, closed, err := decorationPoints(d)
		if err != nil {
			t.Fatal(err)
		}
		var moved strings.Builder
		for i, p := range vertices {
			command := " L"
			if i == 0 {
				command = "M"
			}
			fmt.Fprintf(&moved, "%s%d %d", command, p[0]+dst[0]-src[0], p[1]+dst[1]-src[1])
		}
		if closed {
			moved.WriteString(" z")
		}
		before := []byte("d=\"" + d + "\"")
		if bytes.Count(svg, before) != 1 || moved.String() == d {
			t.Fatalf("%s: fixture does not select exactly one decoration to move", id)
		}
		return bytes.Replace(svg, before, []byte("d=\""+moved.String()+"\""), 1)
	}
	t.Fatalf("no relation %s", id)
	return nil
}

func TestVisibleClassRelationships(t *testing.T) {
	first, err := contract.Assemble(Profiler{}, testGen, []byte(greenhouseModel))
	if err != nil {
		t.Fatal(err)
	}
	again, err := contract.Assemble(Profiler{}, testGen, []byte(greenhouseModel))
	if err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(first.Files, again.Files) {
		t.Fatal("repeated generation changed the artifact bytes")
	}
	svg := first.Files[FileSVG]
	if err := checkGreenhouseRelations(svg); err != nil {
		t.Fatal(err)
	}
	for _, control := range []struct {
		id        string
		fromStart bool
	}{{"Owns", true}, {"Reads", false}} {
		t.Run(control.id+" decoration moved to the opposite endpoint", func(t *testing.T) {
			swapped := moveDecorationToOppositeEnd(t, svg, control.id, control.fromStart)
			err := checkGreenhouseRelations(swapped)
			if err == nil || !strings.Contains(err.Error(), control.id+": ") || !strings.Contains(err.Error(), "wrong visible endpoint") {
				t.Fatalf("want wrong-end rejection for %s, got %v", control.id, err)
			}
		})
	}
}
