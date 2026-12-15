package flowchart

import (
	"github.com/spik3r/clanker-foundry/modeling/diagram/process"
)

type geometry struct {
	base   process.Layout
	shiftX int
}

func layoutOf(m Model) geometry {
	l := process.LayoutOf(processModel(m))
	if m.ChartType == "swimlane" {
		return geometry{base: l}
	}
	minX := l.Width
	for _, n := range l.Nodes {
		w, _, _, _ := shapeSize(findNode(m, n.Node.ID))
		minX = min(minX, n.CX-w/2)
	}
	shift := max(0, minX-20)
	return geometry{base: l, shiftX: shift}
}

func findNode(m Model, id string) Node {
	for _, n := range m.Nodes {
		if n.ID == id {
			return n
		}
	}
	return Node{}
}

// shapeSize returns width, height and the fill/stroke class family.
func shapeSize(n Node) (int, int, string, string) {
	switch n.Kind {
	case "start", "end":
		return 120, 56, "terminalFill", "terminalStroke"
	case "decision":
		return 112, 92, "decisionFill", "decisionStroke"
	case "input", "output":
		return 150, 72, "dataFill", "dataStroke"
	case "data":
		return 150, 76, "dataFill", "dataStroke"
	case "document":
		return 150, 76, "dataFill", "dataStroke"
	case "connector":
		return 72, 72, "dataFill", "dataStroke"
	default:
		return 150, 76, "processFill", "processStroke"
	}
}

func translated(p process.Point, shift int) process.Point {
	return process.Point{X: p.X - shift, Y: p.Y}
}

func nodeBox(n process.NodeBox, modelNode Node, shift int) process.NodeBox {
	w, h, _, _ := shapeSize(modelNode)
	return process.NodeBox{Node: n.Node, Box: process.Box{X: n.CX - w/2 - shift, Y: n.CY - h/2, W: w, H: h}, CX: n.CX - shift, CY: n.CY}
}

func adjustPath(path process.FlowPath, source, target process.NodeBox, sourceModel, targetModel Node, shift int) []process.Point {
	pts := append([]process.Point(nil), path.Points...)
	if len(pts) == 0 {
		return nil
	}
	pts[0] = translated(pts[0], shift)
	pts[len(pts)-1] = translated(pts[len(pts)-1], shift)
	_, _, _, _ = shapeSize(sourceModel)
	sw, sh, _, _ := shapeSize(sourceModel)
	tw, th, _, _ := shapeSize(targetModel)
	sx, sy := source.CX, source.CY
	tx, ty := target.CX, target.CY
	first := path.Points[0]
	if sourceModel.Kind == "decision" {
		if first.Y < source.CY {
			sx, sy = source.CX, source.CY-sh/2
		} else if first.Y > source.CY {
			sx, sy = source.CX, source.CY+sh/2
		} else {
			sx, sy = source.CX+sw/2, source.CY
		}
	} else {
		sx = source.CX + sw/2
	}
	lastPrev := path.Points[len(path.Points)-2]
	if targetModel.Kind == "decision" {
		if lastPrev.Y < target.CY {
			tx, ty = target.CX, target.CY-th/2
		} else if lastPrev.Y > target.CY {
			tx, ty = target.CX, target.CY+th/2
		} else {
			tx, ty = target.CX-tw/2, target.CY
		}
	} else {
		tx = target.CX - tw/2
	}
	pts[0] = process.Point{X: sx - shift, Y: sy}
	pts[len(pts)-1] = process.Point{X: tx - shift, Y: ty}
	return compactPoints(pts)
}

func compactPoints(in []process.Point) []process.Point {
	out := make([]process.Point, 0, len(in))
	for _, p := range in {
		if len(out) == 0 || out[len(out)-1] != p {
			out = append(out, p)
		}
	}
	return out
}
