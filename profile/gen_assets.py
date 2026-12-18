"""Gera os SVGs animados (SMIL + CSS) do perfil. Rode: python profile/gen_assets.py"""
import os
from theme import *

OUT = os.path.dirname(os.path.abspath(__file__))
USER = "sandro@github"


def save(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("ok", name)


# ----------------------------------------------------------------- cabeçalho
PHRASES = [
    "construindo SaaS com React e Supabase",
    "da tabela do banco até a tela",
    "IA aplicada a produtos reais",
    "dando aula de Desenvolvimento de Sistemas",
]


def typing(x, y, size=24, fill=TEXT, per=4.2):
    """Frases que são digitadas, ficam um tempo e são apagadas, em laço."""
    n, cw = len(PHRASES), size * 0.6
    total = per * n
    defs, texts, curs = [], [], []
    for i, ph in enumerate(PHRASES):
        w = round(len(ph) * cw, 1)
        a, b, c, d = i / n, i / n + 0.34 / n, i / n + 0.9 / n, (i + 1) / n
        kt, vals = [0.0], [0]
        for t, v in ((a, 0), (b, w), (c, w), (d, 0)):
            if t > kt[-1] + 1e-6:
                kt.append(t)
                vals.append(v)
            else:
                vals[-1] = v
        if kt[-1] < 1:
            kt.append(1.0)
            vals.append(0)
        ks = ";".join(f"{k:.4f}" for k in kt)
        vs = ";".join(str(v) for v in vals)
        defs.append(
            f'<clipPath id="ty{i}"><rect x="{x}" y="{y - size}" height="{size + 12}" width="0">'
            f'<animate attributeName="width" dur="{total}s" repeatCount="indefinite" calcMode="linear" '
            f'keyTimes="{ks}" values="{vs}"/></rect></clipPath>'
        )
        texts.append(
            f'<g clip-path="url(#ty{i})">{text(x, y, ph, size, fill, MONO, 500)}</g>'
        )
        curx = ";".join(str(round(x + v + 2, 1)) for v in vals)
        vis = ";".join("1" if (k >= a - 1e-6 and k <= d + 1e-6) else "0" for k in kt)
        curs.append(
            f'<rect y="{y - size + 2}" width="11" height="{size}" fill="{AMBER}" opacity="0">'
            f'<animate attributeName="x" dur="{total}s" repeatCount="indefinite" calcMode="linear" keyTimes="{ks}" values="{curx}"/>'
            f'<animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{ks}" values="{vis}"/></rect>'
        )
    return "".join(defs), "".join(texts) + "".join(curs)


def code_line(i, y, parts, delay):
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
    return (
        f'<text x="790" y="{y}" font-family="{MONO}" font-size="13" opacity="0" xml:space="preserve">{spans}'
        f'<animate attributeName="opacity" from="0" to="1" dur=".35s" begin="{delay}s" fill="freeze"/></text>'
    )


def header():
    W, H = 1200, 360
    tdefs, tbody = typing(96, 252)
    code = [
        ([("const ", PINK), ("sandro", BLUE), (" = {", TEXT)]),
        ([("  local: ", MUTED), ('"Irati, PR"', GREEN), (",", TEXT)]),
        ([("  formacao: ", MUTED), ('"Ciência da Computação"', GREEN), (",", TEXT)]),
        ([("  pos: ", MUTED), ('["IA", "Cybersecurity"]', GREEN), (",", TEXT)]),
        ([("  produtos: ", MUTED), ('["Musical", "Clínicas",', GREEN)]),
        ([("             ", MUTED), ('"Cardápio"]', GREEN), (",", TEXT)]),
        ([("  foco: ", MUTED), ('["web", "dados", "IA"]', GREEN), (",", TEXT)]),
        ([("};", TEXT)]),
    ]
    cl = "".join(code_line(i, 128 + i * 22, p, 1.4 + i * 0.28) for i, p in enumerate(code))
    body = f"""
<defs>
  <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{AMBER}" fill-opacity=".10"/></pattern>
  <radialGradient id="g1" cx=".16" cy=".2" r=".55"><stop offset="0" stop-color="{AMBER}" stop-opacity=".26"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
  <radialGradient id="g2" cx=".85" cy=".9" r=".5"><stop offset="0" stop-color="{GREEN}" stop-opacity=".16"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>
  <linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="{AMBER}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
  <clipPath id="rv"><rect x="0" y="0" width="0" height="{H}"><animate attributeName="width" from="0" to="720" dur="1.3s" begin=".15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect></clipPath>
  {tdefs}
</defs>
<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="14" fill="url(#dots)"/>
<rect width="{W}" height="{H}" rx="14" fill="url(#g1)"/>
<rect width="{W}" height="{H}" rx="14" fill="url(#g2)"/>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{BORDER}"/>
<circle cx="66" cy="52" r="4.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.25;1" dur="1.8s" repeatCount="indefinite"/></circle>
{text(80, 57, "~/SandroVolski  ·  online  ·  Irati, PR", 12.5, MUTED, MONO, 400, extra='letter-spacing="1.5"')}
<g clip-path="url(#rv)">{text(58, 150, "Sandro Volski", 82, "url(#name)", SANS, 800, extra='letter-spacing="-2"')}</g>
<rect x="62" y="170" width="0" height="4" rx="2" fill="{AMBER}"><animate attributeName="width" from="0" to="120" dur=".9s" begin=".9s" fill="freeze"/></rect>
<rect x="188" y="170" width="0" height="4" rx="2" fill="{GREEN}"><animate attributeName="width" from="0" to="36" dur=".6s" begin="1.3s" fill="freeze"/></rect>
<g opacity="0">{text(60, 206, "DESENVOLVEDOR FULL-STACK  ·  IA APLICADA  ·  SAAS EM PRODUÇÃO", 13, "#cfe3d6", MONO, 500, extra='letter-spacing="2.4"')}<animate attributeName="opacity" from="0" to="1" dur=".6s" begin="1.2s" fill="freeze"/></g>
{text(60, 252, "›", 24, AMBER, MONO, 700)}
{tbody}
{text(60, 308, "REACT  ·  TYPESCRIPT  ·  NODE  ·  PYTHON  ·  SUPABASE  ·  SQL", 11.5, MUTED, MONO, 400, extra='letter-spacing="2"')}
<rect x="760" y="70" width="380" height="226" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
<circle cx="782" cy="90" r="5" fill="#ff5f57"/><circle cx="800" cy="90" r="5" fill="#febc2e"/><circle cx="818" cy="90" r="5" fill="#28c840"/>
{text(1120, 94, "sandro.ts", 11, MUTED, MONO, 400, "end")}
<line x1="760" y1="106" x2="1140" y2="106" stroke="{BORDER}"/>
{cl}
<rect x="790" y="274" width="8" height="14" fill="{AMBER}" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.01;.5;.51;1" dur="1.1s" begin="4s" repeatCount="indefinite"/></rect>
"""
    save("header.svg", svg(W, H, body, "Sandro Volski, Desenvolvedor Full-Stack"))


# ------------------------------------------------------------------- títulos
def title(slug, num, cmd, tag):
    W, H = 880, 56
    cx = 52 + (len(USER) + 3 + len(cmd)) * 9.05 + 6
    body = f"""
<rect width="{W}" height="{H}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>
<rect width="4" height="{H}" rx="2" fill="{AMBER}"><animate attributeName="height" from="0" to="{H}" dur=".6s" fill="freeze"/></rect>
{text(22, 34, num, 14, AMBER, MONO, 700)}
{text(52, 34, USER, 15, GREEN, MONO, 600)}{text(52 + len(USER) * 9.05, 34, ":~$ " + cmd, 15, TEXT, MONO, 600, extra='xml:space="preserve"')}
<rect x="{cx}" y="19" width="9" height="17" fill="{AMBER}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>
{text(W - 22, 33, tag, 11, MUTED, MONO, 500, "end", 'letter-spacing="2"')}
"""
    save(f"title-{slug}.svg", svg(W, H, body, f"{num} / {tag}"))


# ----------------------------------------------------------------- sobre
def about():
    W, H = 880, 200
    para = (
        "Desenvolvedor Full-Stack formado em Ciência da Computação (Unicentro), pós-graduado em Inteligência "
        "Artificial e em Cybersecurity. Crio produtos do banco de dados à interface, para web e mobile, com IA "
        "aplicada. Tenho SaaS em produção e dou aulas de Desenvolvimento de Sistemas no SENAI, em Irati."
    )
    out = [f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="12"/></clipPath>'
           f'<linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="{AMBER}" stop-opacity="0"/><stop offset=".5" stop-color="{AMBER}" stop-opacity=".16"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></linearGradient></defs>',
           f'<rect width="{W}" height="{H}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
           f'<g clip-path="url(#c)"><rect x="-200" y="0" width="200" height="{H}" fill="url(#s)"><animate attributeName="x" values="-200;{W};{W}" keyTimes="0;.55;1" dur="6s" repeatCount="indefinite"/></rect></g>']
    for i, ln in enumerate(wrap(para, 88)):
        out.append(
            f'<g opacity="0">{text(30, 42 + i * 28, ln, 17, TEXT)}'
            f'<animate attributeName="opacity" from="0" to="1" dur=".5s" begin="{.2 + i * .25}s" fill="freeze"/></g>'
        )
    chp, _ = chips(30, 160, ["Irati · PR", "SENAI", "Autobotize", "Aberto a oportunidades"], AMBER)
    out.append(chp)
    save("about-card.svg", svg(W, H, "\n".join(out), "Sobre o Sandro"))


# -------------------------------------------------------------- projetos
def project(slug, kicker, name, desc, stack, color, status, small=False):
    W, H = 432, 196
    out = [f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="12"/></clipPath>'
           f'<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="{color}" stop-opacity="0"/><stop offset=".5" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>'
           f'<radialGradient id="gl" cx=".9" cy=".1" r=".8"><stop offset="0" stop-color="{color}" stop-opacity=".18"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>',
           f'<rect width="{W}" height="{H}" rx="12" fill="{PANEL}"/><rect width="{W}" height="{H}" rx="12" fill="url(#gl)"/>',
           f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="{BORDER}"/>',
           f'<g clip-path="url(#c)"><rect x="-160" y="0" width="160" height="3" fill="url(#t)"><animate attributeName="x" values="-160;{W};{W}" keyTimes="0;.6;1" dur="4s" repeatCount="indefinite"/></rect></g>',
           text(24, 38, kicker, 11, color, MONO, 700, extra='letter-spacing="2"'),
           text(24, 72, name, 26, TEXT, SANS, 800)]
    sw = len(status) * 7.4 + 34
    out.append(
        f'<rect x="{W - sw - 18}" y="22" width="{sw}" height="22" rx="11" fill="{GREEN if "PROD" in status or "AR" in status else AMBER}" fill-opacity=".12" stroke="{GREEN if "PROD" in status or "AR" in status else AMBER}" stroke-opacity=".5"/>'
        f'<circle cx="{W - sw - 18 + 13}" cy="33" r="3.5" fill="{GREEN if "PROD" in status or "AR" in status else AMBER}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        + text(W - sw - 18 + 22, 37.5, status, 10.5, GREEN if "PROD" in status or "AR" in status else AMBER, MONO, 700, extra='letter-spacing="1"')
    )
    for i, ln in enumerate(wrap(desc, 50)[:3]):
        out.append(text(24, 100 + i * 21, ln, 14, "#bcd0c3"))
    chp, _ = chips(24, 158, stack, color)
    out.append(chp)
    save(f"project-{slug}.svg", svg(W, H, "\n".join(out), name))


PROJECTS = [
    ("musical", "SAAS · ESCOLAS DE MÚSICA", "Gestão Musical", "Alunos, turmas, agenda, financeiro e CRM, com confirmação de aula pelo WhatsApp. Já com cliente ativo.", ["React", "TypeScript", "Supabase"], AMBER, "EM PRODUÇÃO"),
    ("clinicas", "SAAS · CLÍNICAS", "Gestão de Clínicas", "Agendamento online, prontuário, financeiro e IA aplicada, com cobrança recorrente pelo Stripe.", ["React", "Supabase", "Stripe"], MINT, "EM PRODUÇÃO"),
    ("cardapio", "SAAS · RESTAURANTES", "Cardápio 3D", "Prato em 3D sobre a mesa do cliente, cadastro por foto lido por IA e pedido direto na cozinha.", ["3D", "IA", "Pix"], PINK, "NO AR"),
    ("tintalandia", "LOJA · LIVROS DE COLORIR", "Tintalândia", "Livros de colorir e historinhas em PDF, com compra por Pix, boleto ou cartão e entrega por e-mail.", ["Loja", "PDF", "Pix"], BLUE, "NO AR"),
    ("vita", "APP · ROTINA E FINANÇAS", "Vita", "Organização da vida: agenda, tarefas, orçamentos e investimentos, com assistente de IA.", ["React", "TanStack", "Supabase"], GREEN, "EM CONSTRUÇÃO"),
    ("portfolio", "SITE · MOVIMENTO NA ROLAGEM", "Portfólio", "Site com animações guiadas pela rolagem, feito com React e GSAP, publicado no GitHub Pages.", ["React", "GSAP", "Vite"], AMBER, "NO AR"),
]


# ---------------------------------------------------------- tecnologias
def stack():
    W, H = 880, 64
    items = ["React", "TypeScript", "JavaScript", "Node.js", "Python", "PHP", "C#", ".NET", "SQL", "PostgreSQL",
             "MySQL", "Supabase", "Docker", "Git", "n8n", "Tailwind", "GSAP", "Stripe"]
    row, x = [], 0
    for i, lab in enumerate(items):
        col = [AMBER, GREEN, MINT, BLUE, PINK][i % 5]
        b, w = chip(x, 20, lab, col, 14)
        row.append(b)
        x += w + 12
    row = "".join(row)
    body = f"""
<defs><linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask></defs>
<rect width="{W}" height="{H}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>
<g mask="url(#m)"><g>{row}<g transform="translate({x},0)">{row}</g>
<animateTransform attributeName="transform" type="translate" from="0 0" to="-{x} 0" dur="{len(items) * 2.2}s" repeatCount="indefinite"/></g></g>
"""
    save("stack.svg", svg(W, H, body, "Tecnologias: " + ", ".join(items)))


def footer():
    W, H = 1200, 90
    body = f"""
<rect width="{W}" height="{H}" rx="14" fill="{BG}" stroke="{BORDER}"/>
<rect x="60" y="64" width="0" height="3" rx="1.5" fill="{AMBER}"><animate attributeName="width" values="0;1080;0" keyTimes="0;.5;1" dur="6s" repeatCount="indefinite"/></rect>
{text(600, 40, "Obrigado pela visita. Vamos conversar?", 20, TEXT, SANS, 600, "middle")}
"""
    save("footer.svg", svg(W, H, body, "Obrigado pela visita"))


if __name__ == "__main__":
    header()
    title("about", "01", "whoami", "SOBRE")
    title("projects", "02", "ls produtos/ --producao", "PRODUTOS")
    title("stack", "03", "cat stack.txt", "TECNOLOGIAS")
    title("stats", "04", "git log --stat", "ATIVIDADE")
    title("contact", "05", "echo contato", "CONTATO")
    about()
    for p in PROJECTS:
        project(*p)
    stack()
    footer()
