"""Gera o card de atividade (rosca de linguagens + números) com dados reais do GitHub.

Local: usa o token do `gh` (gh auth login). Na Action: usa o segredo METRICS_TOKEN (variável GH_TOKEN).
Os números incluem repositórios privados, mas nenhum nome de repositório privado aparece.
"""
import json
import math
import os
import subprocess
import sys
import urllib.request

from theme import *

OUT = os.path.dirname(os.path.abspath(__file__))
IGNORED = {"Jupyter Notebook", "Dockerfile", "Makefile"}

Q = """query($login:String!){
  user(login:$login){
    followers{ totalCount }
    repositories(ownerAffiliations:OWNER, isFork:false, first:100){
      totalCount
      nodes{ stargazerCount languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } }
    }
  }
}"""


def token():
    t = os.environ.get("GH_TOKEN")
    if t:
        return t
    try:
        return subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    except Exception:
        sys.exit("Sem token: defina GH_TOKEN ou rode `gh auth login`.")


def collect(login):
    body = json.dumps({"query": Q, "variables": {"login": login}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body,
                                 headers={"Authorization": f"bearer {token()}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if "errors" in data:
        sys.exit(json.dumps(data["errors"]))
    u = data["data"]["user"]
    langs = {}
    for n in u["repositories"]["nodes"]:
        for e in n["languages"]["edges"]:
            nm = e["node"]["name"]
            if nm in IGNORED:
                continue
            langs.setdefault(nm, [0, e["node"]["color"] or MUTED])
            langs[nm][0] += e["size"]
    return {
        "repos": u["repositories"]["totalCount"],
        "langs": sorted(((k, v[0], v[1]) for k, v in langs.items()), key=lambda x: -x[1]),
    }


def save(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("ok", name)


def stats_card(d):
    from gen_assets import p_count
    W, H = 880, 300
    top = d["langs"][:6]
    total = sum(s for _, s, _ in top) or 1
    cx, cy, r = 150, 150, 92
    out = [f'<rect width="{W}" height="{H}" rx="16" fill="{PANEL}" stroke="{BORDER}"/>',
           f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{PANEL2}" stroke-width="30"/>']
    cum = 0.0
    for i, (nm, sz, col) in enumerate(top):
        pct = sz / total * 100
        gap = 0.6
        seg = max(pct - gap, 0.5)
        out.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="30" pathLength="100" '
            f'stroke-dasharray="0 100" stroke-dashoffset="{-cum:.2f}" transform="rotate(-90 {cx} {cy})">'
            f'<animate attributeName="stroke-dasharray" from="0 100" to="{seg:.2f} {100 - seg:.2f}" dur=".9s" begin="{.2 + i * .18:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></circle>'
        )
        cum += pct
    out.append(text(cx, cy - 2, top[0][0], 17, TEXT, SANS, 800, "middle"))
    out.append(text(cx, cy + 20, f"{top[0][1] / total * 100:.0f}% do código", 12, MUTED, MONO, 500, "middle"))
    for i, (nm, sz, col) in enumerate(top):
        y = 64 + i * 38
        b = 0.5 + i * 0.12
        out.append(
            f'<g opacity="0"><circle cx="300" cy="{y}" r="7" fill="{col}"/>{text(318, y + 5, nm, 15, TEXT, SANS, 600)}'
            f'{text(500, y + 5, f"{sz / total * 100:.1f}%", 13, MUTED, MONO, 600, "end")}'
            f'<animate attributeName="opacity" from="0" to="1" dur=".4s" begin="{b}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="-14 0" to="0 0" dur=".5s" begin="{b}s" fill="freeze"/></g>'
        )
    tiles = [("repositórios", d["repos"], AMBER), ("linguagens", len(d["langs"]), GREEN), ("produtos no ar", p_count(), MINT)]
    for i, (lab, val, col) in enumerate(tiles):
        y = 34 + i * 88
        b = 0.7 + i * 0.25
        out.append(
            f'<g opacity="0"><rect x="560" y="{y}" width="296" height="76" rx="14" fill="{PANEL2}" stroke="{col}" stroke-opacity=".5"/>'
            f'{text(584, y + 52, str(val), 44, col, SANS, 800)}{text(640 + len(str(val)) * 14, y + 46, lab, 14, "#cfe3d6", MONO, 600)}'
            f'<animate attributeName="opacity" from="0" to="1" dur=".5s" begin="{b}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="24 0" to="0 0" dur=".6s" begin="{b}s" fill="freeze"/></g>'
        )
    save("stats.svg", svg(W, H, "\n".join(out), "Linguagens mais usadas e números do GitHub"))


if __name__ == "__main__":
    stats_card(collect(os.environ.get("GH_USER", "SandroVolski")))
