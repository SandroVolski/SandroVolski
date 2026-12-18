"""Paleta e helpers compartilhados pelos geradores de SVG do perfil (tema mata + pinhão, igual ao portfólio)."""
from html import escape

BG = "#0a1410"
PANEL = "#101c16"
PANEL2 = "#15251d"
BORDER = "#24372d"
TEXT = "#eaf2ec"
MUTED = "#86a091"
AMBER = "#f0a53a"
AMBER2 = "#d98a1c"
GREEN = "#4ade80"
MINT = "#5eead4"
PINK = "#f472b6"
BLUE = "#60a5fa"

SANS = "'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Code',Consolas,'SF Mono',Menlo,monospace"


def esc(s):
    return escape(str(s), quote=True)


def svg(w, h, body, title=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
        f"<title>{esc(title)}</title>\n{body}\n</svg>\n"
    )


def text(x, y, s, size=16, fill=TEXT, font=SANS, weight=400, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'
    )


def chip(x, y, label, color=AMBER, size=12):
    w = int(len(label) * size * 0.62) + 20
    body = (
        f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" fill="{color}" fill-opacity=".12" '
        f'stroke="{color}" stroke-opacity=".45"/>'
        + text(x + w / 2, y + 16.5, label, size, color, MONO, 600, "middle")
    )
    return body, w


def chips(x, y, labels, color=AMBER, gap=8, size=12):
    out = []
    for lab in labels:
        b, w = chip(x, y, lab, color, size)
        out.append(b)
        x += w + gap
    return "".join(out), x


def wrap(s, n):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines
