package tesserae

import (
	"encoding/xml"
	"fmt"
	"strings"
)

type svgNode struct {
	XMLName  xml.Name
	Attrs    []xml.Attr `xml:",any,attr"`
	Text     string     `xml:",chardata"`
	Children []svgNode  `xml:",any"`
}

type sceneView struct {
	ViewBox  string        `json:"viewBox"`
	FontSize string        `json:"fontSize,omitempty"`
	Alt      string        `json:"alt"`
	Styles   []styleRule   `json:"styles"`
	Elements []drawingNode `json:"elements"`
}

type styleRule struct {
	Selector string            `json:"selector"`
	Style    map[string]string `json:"style"`
}

type drawingNode struct {
	Tag      string            `json:"tag"`
	Attrs    map[string]string `json:"attrs,omitempty"`
	Text     string            `json:"text,omitempty"`
	Children []drawingNode     `json:"children,omitempty"`
}

func readScene(native []byte) (string, *sceneView, error) {
	var root svgNode
	if err := xml.Unmarshal(native, &root); err != nil || root.XMLName.Local != "svg" {
		return "", nil, fmt.Errorf("expected native SVG diagram: %v", err)
	}
	var title string
	scene := &sceneView{Styles: []styleRule{}, Elements: []drawingNode{}}
	for _, attr := range root.Attrs {
		switch attr.Name.Local {
		case "viewBox":
			scene.ViewBox = attr.Value
		case "font-size":
			scene.FontSize = attr.Value
		}
	}
	for _, node := range root.Children {
		switch node.XMLName.Local {
		case "title":
			title = node.Text
		case "desc":
			scene.Alt = node.Text
		case "style":
			rules, err := readStyle(node.Text)
			if err != nil {
				return "", nil, err
			}
			scene.Styles = append(scene.Styles, rules...)
		default:
			drawing, err := readDrawing(node)
			if err != nil {
				return "", nil, err
			}
			scene.Elements = append(scene.Elements, drawing)
		}
	}
	if scene.ViewBox == "" || len(scene.Elements) == 0 {
		return "", nil, fmt.Errorf("diagram scene has no viewport or drawing")
	}
	if err := heading(title); err != nil {
		return "", nil, err
	}
	return title, scene, nil
}

// These are the primitives emitted by the reviewed native diagram profiles.
// Data attributes identify Foundry internals and are omitted from the view.
func readDrawing(node svgNode) (drawingNode, error) {
	result := drawingNode{Tag: node.XMLName.Local}
	switch result.Tag {
	case "text", "tspan", "title", "desc":
		result.Text = node.Text
	case "g", "rect", "line", "circle", "ellipse", "path", "polygon", "polyline", "defs", "marker":
	default:
		return drawingNode{}, fmt.Errorf("diagram element %q has no Tesserae mapping", result.Tag)
	}
	for _, attr := range node.Attrs {
		key := attr.Name.Local
		if strings.HasPrefix(key, "data-") {
			continue
		}
		if attr.Name.Space != "" {
			return drawingNode{}, fmt.Errorf("diagram attribute %q is namespaced", key)
		}
		if result.Attrs == nil {
			result.Attrs = make(map[string]string)
		}
		result.Attrs[key] = attr.Value
	}
	for _, child := range node.Children {
		element, err := readDrawing(child)
		if err != nil {
			return drawingNode{}, err
		}
		result.Children = append(result.Children, element)
	}
	return result, nil
}

func readStyle(css string) ([]styleRule, error) {
	var rules []styleRule
	for tail := strings.TrimSpace(css); tail != ""; tail = strings.TrimSpace(tail) {
		selector, body, ok := strings.Cut(tail, "{")
		if !ok {
			return nil, fmt.Errorf("incomplete diagram style")
		}
		declarations, remainder, ok := strings.Cut(body, "}")
		if !ok {
			return nil, fmt.Errorf("incomplete diagram style declaration")
		}
		rule := styleRule{Selector: strings.TrimSpace(selector), Style: map[string]string{}}
		for entry := range strings.SplitSeq(declarations, ";") {
			if strings.TrimSpace(entry) == "" {
				continue
			}
			name, value, ok := strings.Cut(entry, ":")
			if !ok {
				return nil, fmt.Errorf("invalid diagram style declaration")
			}
			rule.Style[strings.TrimSpace(name)] = strings.TrimSpace(value)
		}
		rules = append(rules, rule)
		tail = remainder
	}
	return rules, nil
}
