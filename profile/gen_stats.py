"""Gera os cards de atividade (stats, linguagens e mapa de contribuições) com dados reais do GitHub.

Local: usa o token do `gh` (gh auth login). Na Action: usa o segredo METRICS_TOKEN (variável GH_TOKEN).
Os números incluem contribuições em repositórios privados, mas nenhum nome de repositório privado aparece.
"""
import datetime as dt
import json
import os
import subprocess
import sys
import urllib.request

from theme import *

OUT = os.path.dirname(os.path.abspath(__file__))
IGNORED = {"Jupyter Notebook", "Dockerfile", "Makefile"}

Q = """query($login:String!,$from:DateTime!,$to:DateTime!){
  user(login:$login){
    followers{ totalCount }
    contributionsCollection(from:$from,to:$to){
      totalCommitContributions totalPullRequestContributions totalIssueContributions restrictedContributionsCount
      contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } }
    }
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
    now = dt.datetime.now(dt.timezone.utc)
    body = json.dumps({"query": Q, "variables": {
        "login": login, "from": (now - dt.timedelta(days=364)).strftime("%Y-%m-%dT00:00:00Z"),
        "to": now.strftime("%Y-%m-%dT%H:%M:%SZ")}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body,
                                 headers={"Authorization": f"bearer {token()}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if "errors" in data:
        sys.exit(json.dumps(data["errors"]))
    u = data["data"]["user"]
    cc = u["contributionsCollection"]
    langs = {}
    stars = 0
    for n in u["repositories"]["nodes"]:
        stars += n["stargazerCount"]
        for e in n["languages"]["edges"]:
            nm = e["node"]["name"]
            if nm in IGNORED:
                continue
            langs.setdefault(nm, [0, e["node"]["color"] or MUTED])
            langs[nm][0] += e["size"]
    return {
        "year": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"], "prs": cc["totalPullRequestContributions"],
        "repos": u["repositories"]["totalCount"], "stars": stars, "followers": u["followers"]["totalCount"],
        "weeks": [[d["contributionCount"] for d in w["contributionDays"]] for w in cc["contributionCalendar"]["weeks"]],
        "langs": sorted(((k, v[0], v[1]) for k, v in langs.items()), key=lambda x: -x[1])[:6],
    }


def save(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("ok", name)


def stats_card(d):
    W, H = 880, 130
    from gen_assets import PROJECTS
    no_ar = sum(1 for p in PROJECTS if p[6] in ("EM PRODUÇÃO", "NO AR"))
    items = [("repositórios", d["repos"]), ("linguagens", len(d["langs"])), ("produtos no ar", no_ar),
             ("contribuições no ano", d["year"])]
    if d["year"] < 200:   # mapa e contagem só aparecem quando refletem a atividade real
        items = items[:3]
    cw = W / len(items)
    out = [f'<rect width="{W}" height="{H}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>']
    for i, (lab, val) in enumerate(items):
        x = cw * i + cw / 2
        b = 0.15 + i * 0.12
        out.append(
            f'<g opacity="0"><g>{text(x, 66, f"{val:,}".replace(",", "."), 40, AMBER if i == 2 else TEXT, SANS, 800, "middle")}'
            f'{text(x, 92, lab, 12, MUTED, MONO, 500, "middle", "letter-spacing=\"1\"")}</g>'
            f'<animate attributeName="opacity" from="0" to="1" dur=".6s" begin="{b}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" dur=".6s" begin="{b}s" fill="freeze"/></g>'
        )
        if i:
            out.append(f'<line x1="{cw * i}" y1="30" x2="{cw * i}" y2="100" stroke="{BORDER}"/>')
    out.append(f'<rect x="40" y="112" width="0" height="3" rx="1.5" fill="{AMBER}"><animate attributeName="width" from="0" to="{W - 80}" dur="1.4s" fill="freeze"/></rect>')
    save("stats.svg", svg(W, H, "\n".join(out), "Estatísticas do GitHub"))


def langs_card(d):
    W = 880
    langs = d["langs"]
    total = sum(s for _, s, _ in langs) or 1
    H = 56 + len(langs) * 34
    out = [f'<rect width="{W}" height="{H}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
           text(28, 36, "LINGUAGENS MAIS USADAS", 12, MUTED, MONO, 700, extra='letter-spacing="2"')]
    for i, (nm, sz, col) in enumerate(langs):
        y = 62 + i * 34
        pct = sz / total * 100
        bw = max(4, (W - 300) * pct / 100 / (langs[0][1] / total))
        bw = min(bw, W - 300)
        out.append(text(28, y + 13, nm, 14, TEXT, SANS, 600))
        out.append(f'<rect x="170" y="{y}" width="{W - 300}" height="16" rx="8" fill="{PANEL2}"/>')
        out.append(f'<rect x="170" y="{y}" width="0" height="16" rx="8" fill="{col}"><animate attributeName="width" from="0" to="{bw:.1f}" dur="1s" begin="{i * .12}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect>')
        out.append(text(W - 28, y + 13, f"{pct:.1f}%", 13, MUTED, MONO, 500, "end"))
    save("langs.svg", svg(W, H, "\n".join(out), "Linguagens mais usadas"))


def heatmap(d):
    W, H = 880, 188
    weeks = d["weeks"][-53:]
    mx = max((c for w in weeks for c in w), default=1) or 1
    ramp = ["#16251d", "#5b4513", "#8f6516", "#c88a1f", AMBER]
    out = [f'<rect width="{W}" height="{H}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
           text(28, 34, f"{d['year']} CONTRIBUIÇÕES NO ÚLTIMO ANO", 12, MUTED, MONO, 700, extra='letter-spacing="2"')]
    cell, gap = 13, 3
    x0 = (W - len(weeks) * (cell + gap) + gap) / 2
    for wi, w in enumerate(weeks):
        for di, c in enumerate(w):
            lvl = 0 if c == 0 else min(4, 1 + int(3 * c / mx))
            out.append(
                f'<rect x="{x0 + wi * (cell + gap):.1f}" y="{52 + di * (cell + gap)}" width="{cell}" height="{cell}" rx="3" fill="{ramp[lvl]}" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" dur=".3s" begin="{wi * .03:.2f}s" fill="freeze"/></rect>'
            )
    out.append(text(28, H - 16, "menos", 11, MUTED, MONO))
    for i, c in enumerate(ramp):
        out.append(f'<rect x="{72 + i * 18}" y="{H - 27}" width="13" height="13" rx="3" fill="{c}"/>')
    out.append(text(72 + 5 * 18 + 6, H - 16, "mais", 11, MUTED, MONO))
    save("heatmap.svg", svg(W, H, "\n".join(out), "Contribuições no último ano"))


if __name__ == "__main__":
    data = collect(os.environ.get("GH_USER", "SandroVolski"))
    stats_card(data)
    langs_card(data)
    if data["year"] >= 200:   # mapa só quando há atividade pública/privada suficiente
        heatmap(data)
