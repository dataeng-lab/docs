import json, zlib, base64, math
from html import escape
FONT = "Helvetica, Arial, sans-serif"
INK, GREY, MUTED = "#1e1e1e", "#495057", "#868e96"
GREEN, BLUE, RED, ORANGE, VIOLET = "#2f9e44", "#1971c2", "#e03131", "#f08c00", "#6741d9"
F_GREY, F_GREEN, F_BLUE, F_RED, F_YELLOW, F_VIOLET, F_ORANGE = "#e9ecef", "#b2f2bb", "#a5d8ff", "#ffc9c9", "#ffec99", "#d0bfff", "#ffd8a8"
els, svg = [], []
_seed = [1000]
_ids = {}

def uid(p):
    _ids[p] = _ids.get(p, 0) + 1
    return f"{p}-{_ids[p]}"

def base(type, x, y, w, h, stroke=INK, bg="transparent", dash=False, sw=2, opacity=100):
    _seed[0] += 2
    return {"angle": 0, "strokeColor": stroke, "backgroundColor": bg, "fillStyle": "solid",
            "strokeWidth": sw, "strokeStyle": "dashed" if dash else "solid", "roughness": 0,
            "opacity": opacity, "groupIds": [], "frameId": None, "roundness": None,
            "seed": _seed[0], "version": 1, "versionNonce": _seed[0] + 1, "isDeleted": False,
            "boundElements": None, "updated": 1765100000000, "link": None, "locked": False,
            "id": uid(type), "type": type, "x": x, "y": y, "width": w, "height": h}

def tw(t, fs): return round(len(t) * fs * 0.52, 2)

def text(x, y, t, fs=14, color=GREY, anchor="start", container=None, bold=False):
    """y is the top of the first line. t may contain newlines."""
    lines = t.split("\n")
    w = max(tw(l, fs) for l in lines); lh = fs * 1.25; h = lh * len(lines)
    ex = x if anchor == "start" else (x - w / 2 if anchor == "middle" else x - w)
    e = base("text", ex, y, w, h, stroke=color)
    e.update({"text": t, "originalText": t, "fontSize": fs, "fontFamily": 2,
              "textAlign": {"start": "left", "middle": "center", "end": "right"}[anchor],
              "verticalAlign": "middle" if container else "top", "containerId": container,
              "autoResize": True, "lineHeight": 1.25})
    els.append(e)
    fw = ' font-weight="bold"' if bold else ""
    for i, l in enumerate(lines):
        svg.append(f'<text x="{x}" y="{y + fs + i * lh:.1f}" font-family="{FONT}" font-size="{fs}" fill="{color}" text-anchor="{anchor}"{fw}>{escape(l)}</text>')
    return e

def _fill(f): return "none" if f == "transparent" else f
def _da(d): return ' stroke-dasharray="8 10"' if d else ""

def rect(x, y, w, h, fill="transparent", stroke=INK, dash=False, label=None, fs=15, color=INK, sw=2, opacity=100, bold=False):
    e = base("rectangle", x, y, w, h, stroke=stroke, bg=fill, dash=dash, sw=sw, opacity=opacity)
    els.append(e)
    op = f' opacity="{opacity/100}"' if opacity != 100 else ""
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{_fill(fill)}" stroke="{stroke if sw else "none"}" stroke-width="{sw}"{_da(dash)}{op}/>')
    if label:
        n = label.count("\n") + 1
        t = text(x + w / 2, y + h / 2 - fs * 1.25 * n / 2 + 1, label, fs, color, "middle", container=e["id"], bold=bold)
        e["boundElements"] = [{"type": "text", "id": t["id"]}]
    return e

def diamond(cx, cy, w, h, fill="transparent", label=None, fs=15):
    e = base("diamond", cx - w / 2, cy - h / 2, w, h, bg=fill)
    els.append(e)
    svg.append(f'<polygon points="{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}" fill="{_fill(fill)}" stroke="{INK}" stroke-width="2"/>')
    if label:
        n = label.count("\n") + 1
        t = text(cx, cy - fs * 1.25 * n / 2 + 1, label, fs, INK, "middle", container=e["id"])
        e["boundElements"] = [{"type": "text", "id": t["id"]}]

def ellipse(cx, cy, rx, ry, fill="transparent", stroke=INK, dash=False, opacity=100, sw=2):
    els.append(base("ellipse", cx - rx, cy - ry, 2 * rx, 2 * ry, stroke=stroke, bg=fill, dash=dash, opacity=opacity, sw=sw))
    op = f' opacity="{opacity/100}"' if opacity != 100 else ""
    svg.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{_fill(fill)}" stroke="{stroke}" stroke-width="{sw}"{_da(dash)}{op}/>')

def dot(x, y, fill, stroke=None, r=6):
    ellipse(x, y, r, r, fill=fill, stroke=stroke or fill)

def _lin(type, pts, color, sw, dash, head):
    x0, y0 = pts[0]
    rel = [[px - x0, py - y0] for px, py in pts]
    xs = [p[0] for p in rel]; ys = [p[1] for p in rel]
    e = base(type, x0, y0, max(xs) - min(xs), max(ys) - min(ys), stroke=color, sw=sw, dash=dash)
    e.update({"roundness": None, "points": rel, "startBinding": None, "endBinding": None,
              "startArrowhead": None, "endArrowhead": "arrow" if head else None, "lastCommittedPoint": None})
    if type == "arrow": e["elbowed"] = False
    els.append(e)
    da = ' stroke-dasharray="6 6"' if dash else ""
    s = f'<g stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{da}><polyline points="{" ".join(f"{a},{b}" for a, b in pts)}" fill="none"/>'
    if head:
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L; px, py = -uy, ux
        h1 = (round(bx - ux * 10.8 + px * 5.22, 2), round(by - uy * 10.8 + py * 5.22, 2))
        h2 = (round(bx - ux * 10.8 - px * 5.22, 2), round(by - uy * 10.8 - py * 5.22, 2))
        s += f'<polyline points="{h1[0]},{h1[1]} {bx},{by} {h2[0]},{h2[1]}" fill="none" stroke-dasharray="none"/>'
    svg.append(s + "</g>")

def arrow(pts, color=INK, sw=2, dash=False): _lin("arrow", pts, color, sw, dash, True)
def line(pts, color=INK, sw=2, dash=False): _lin("line", pts, color, sw, dash, False)

def save(path, W, H, label):
    scene = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": els,
             "appState": {"viewBackgroundColor": "#ffffff", "gridSize": 20}, "files": {}}
    enc = zlib.compress(json.dumps(scene).encode()).decode("latin1")
    payload = base64.b64encode(json.dumps({"version": "1", "encoding": "bstring", "compressed": True, "encoded": enc}).encode("latin1")).decode()
    out = [f'<svg version="1.1" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(label)}">',
           "<!-- svg-source:excalidraw -->",
           f"<metadata><!-- payload-type:application/vnd.excalidraw+json --><!-- payload-version:2 --><!-- payload-start -->{payload}<!-- payload-end --></metadata>",
           f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>', '<g transform="translate(20 20)">', *svg, "</g>", "</svg>"]
    open(path, "w").write("\n".join(out) + "\n")
