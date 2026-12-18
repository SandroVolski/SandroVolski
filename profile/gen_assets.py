"""Gera os SVGs animados (SMIL) do perfil. Rode: python profile/gen_assets.py

Conceito: painel vivo. Cabeçalho orbital, produtos com mini-demonstrações animadas,
constelação de tecnologias e rosca de linguagens (esta última em gen_stats.py).
"""
import math
import os

from theme import *

OUT = os.path.dirname(os.path.abspath(__file__))


def save(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("ok", name)


def fade(show, hide, dur, delay=0.0, fin=0.03, fout=0.03):
    """<animate> de opacidade: aparece em `show`, some em `hide` (frações 0..1 do ciclo)."""
    kt = [0, show, min(show + fin, hide), hide, min(hide + fout, 1.0), 1.0]
    vals = [0, 0, 1, 1, 0, 0]
    out_kt, out_v = [], []
    for k, v in zip(kt, vals):
        if out_kt and k <= out_kt[-1]:
            k = out_kt[-1] + 1e-4
        out_kt.append(min(k, 1.0))
        out_v.append(v)
    out_kt[-1] = 1.0
    return (f'<animate attributeName="opacity" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" calcMode="linear" '
            f'keyTimes="{";".join(f"{k:.4f}" for k in out_kt)}" values="{";".join(map(str, out_v))}"/>')


def wave(w, y, amp, length, phase=0.0, bottom=None):
    """Caminho de colina senoidal com 2 períodos de largura w (para rolar sem emenda)."""
    pts = []
    n = int(w * 2 / 12)
    for i in range(n + 1):
        x = i * 12
        pts.append(f"{x},{y + amp * math.sin((x / length) * 2 * math.pi + phase):.1f}")
    b = bottom if bottom is not None else y + 400
    return "M" + " L".join(pts) + f" L{w * 2},{b} L0,{b} Z"


def p_count():
    """Produtos no ar ou em produção (Musical, Clínicas, Cardápio, Tintalândia, Portfólio)."""
    return 5


# ================================================================ cabeçalho
def orbit_node(cx, cy, r, ang, label, color, dur, size=11, inc=False):
    x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
    w = len(label) * size * 0.62 + 22
    return (
        f'<g transform="translate({x:.1f},{y:.1f})"><g>'
        f'<rect x="{-w/2:.1f}" y="-13" width="{w:.1f}" height="26" rx="13" fill="{BG}" stroke="{color}" stroke-opacity=".7"/>'
        f'{text(0, 4.5, label, size, color, MONO, 700, "middle")}'
        f'<animateTransform attributeName="transform" type="rotate" from="{0 if inc else 360}" to="{360 if inc else 0}" dur="{dur}s" repeatCount="indefinite"/>'
        f'</g></g>'
    )


def header():
    W, H = 1200, 400
    cx, cy = 925, 205
    words = ["SaaS para negócios reais", "interfaces que as pessoas usam", "IA aplicada ao dia a dia", "do banco de dados à tela"]
    n = len(words)
    per = 3.4
    wtxt = []
    for i, w_ in enumerate(words):
        a, d = i / n, (i + 1) / n
        wtxt.append(
            f'<g opacity="0">{text(228, 262, w_, 27, AMBER, SANS, 700)}{fade(a, d - 0.02, per * n, fin=0.025, fout=0.025)}</g>'
        )
    o1 = [("React", AMBER), ("TypeScript", BLUE), ("Node.js", GREEN)]
    o2 = [("Python", PINK), ("SQL", MINT), ("Supabase", GREEN), ("IA", AMBER), ("Stripe", BLUE)]
    r1, r2 = 96, 158
    g1 = "".join(orbit_node(cx, cy, r1, 2 * math.pi * i / len(o1), l, c, 34, 11) for i, (l, c) in enumerate(o1))
    g2 = "".join(orbit_node(cx, cy, r2, 2 * math.pi * i / len(o2) + .5, l, c, 52, 11, True) for i, (l, c) in enumerate(o2))
    hills = (
        f'<path d="{wave(W, 335, 16, 420, 0.4)}" fill="#12261b" opacity=".9"><animateTransform attributeName="transform" type="translate" from="0 0" to="-{W} 0" dur="40s" repeatCount="indefinite"/></path>'
        f'<path d="{wave(W, 352, 12, 300, 1.7)}" fill="#0d1d15"><animateTransform attributeName="transform" type="translate" from="0 0" to="-{W} 0" dur="26s" repeatCount="indefinite"/></path>'
        f'<path d="{wave(W, 372, 9, 220, 3.1)}" fill="#09130e"><animateTransform attributeName="transform" type="translate" from="0 0" to="-{W} 0" dur="16s" repeatCount="indefinite"/></path>'
    )
    seeds = [(80, 0), (190, 1.3), (310, 2.1), (470, .6), (610, 1.9), (700, 2.8)]
    pin = "".join(
        f'<ellipse cx="{x}" cy="330" rx="4" ry="5.5" fill="{AMBER}" opacity="0">'
        f'<animate attributeName="cy" values="330;120;120" keyTimes="0;.8;1" dur="9s" begin="{b}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;.7;0;0" keyTimes="0;.15;.8;1" dur="9s" begin="{b}s" repeatCount="indefinite"/></ellipse>'
        for x, b in seeds
    )
    tree = (
        f'<g transform="translate(60,34)" fill="none" stroke="{GREEN}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        f'<path pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" d="M16 36V14M16 14 4 8M16 14 28 8M16 22 1 17M16 22 31 17M16 29 3 26M16 29 29 26">'
        f'<animate attributeName="stroke-dashoffset" from="1" to="0" dur="1.6s" begin=".2s" fill="freeze"/></path></g>'
    )
    body = f"""
<defs>
  <radialGradient id="g1" cx=".12" cy=".15" r=".6"><stop offset="0" stop-color="{AMBER}" stop-opacity=".22"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
  <radialGradient id="g2" cx=".78" cy=".5" r=".45"><stop offset="0" stop-color="{GREEN}" stop-opacity=".18"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>
  <linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="{AMBER}"/><stop offset="1" stop-color="{AMBER2}"/></linearGradient>
  <clipPath id="rv"><rect x="0" y="0" width="0" height="{H}"><animate attributeName="width" from="0" to="760" dur="1.4s" begin=".2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect></clipPath>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#g1)"/><rect width="{W}" height="{H}" rx="16" fill="url(#g2)"/>
<g clip-path="url(#card)">{hills}{pin}</g>
{tree}
<rect x="104" y="40" width="0" height="26" rx="13" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".5"><animate attributeName="width" from="0" to="304" dur=".7s" begin=".5s" fill="freeze"/></rect>
<circle cx="122" cy="53" r="4" fill="{GREEN}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>
<g opacity="0">{text(134, 58, "Aberto a oportunidades · Irati, PR", 12.5, "#bff0cf", MONO, 600, extra='textLength="258" lengthAdjust="spacingAndGlyphs"')}<animate attributeName="opacity" from="0" to="1" dur=".4s" begin="1s" fill="freeze"/></g>
<g clip-path="url(#rv)">{text(58, 190, "Sandro Volski", 92, "url(#name)", SANS, 800, extra='letter-spacing="-3"')}</g>
<g opacity="0">{text(60, 232, "Desenvolvedor Full-Stack  ·  IA aplicada", 17, "#cfe3d6", SANS, 500, extra='letter-spacing="1"')}<animate attributeName="opacity" from="0" to="1" dur=".6s" begin="1.2s" fill="freeze"/></g>
<g opacity="0">{text(60, 262, "Eu construo", 27, TEXT, SANS, 600)}<animate attributeName="opacity" from="0" to="1" dur=".6s" begin="1.4s" fill="freeze"/></g>
{"".join(wtxt)}
<circle cx="{cx}" cy="{cy}" r="{r1}" fill="none" stroke="{BORDER}" stroke-dasharray="3 7"><animate attributeName="stroke-dashoffset" from="0" to="-100" dur="14s" repeatCount="indefinite"/></circle>
<circle cx="{cx}" cy="{cy}" r="{r2}" fill="none" stroke="{BORDER}" stroke-dasharray="3 9"><animate attributeName="stroke-dashoffset" from="0" to="100" dur="20s" repeatCount="indefinite"/></circle>
<circle cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{AMBER}" stroke-width="1.5"><animate attributeName="r" values="44;76;76" keyTimes="0;1;1" dur="3s" repeatCount="indefinite"/><animate attributeName="opacity" values=".6;0;0" keyTimes="0;1;1" dur="3s" repeatCount="indefinite"/></circle>
<g transform="translate({cx},{cy})"><circle r="44" fill="{PANEL}" stroke="{AMBER}" stroke-width="2"/>{text(0, 11, "SV", 30, AMBER, SANS, 800, "middle")}</g>
<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="34s" repeatCount="indefinite"/>{g1}</g>
<g><animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="52s" repeatCount="indefinite"/>{g2}</g>
"""
    save("header.svg", svg(W, H, body, "Sandro Volski, Desenvolvedor Full-Stack"))


# ================================================================ seções
def section(slug, label, sub):
    W, H = 880, 76
    body = f"""
<circle cx="14" cy="38" r="7" fill="{AMBER}"/>
<circle cx="14" cy="38" r="7" fill="none" stroke="{AMBER}"><animate attributeName="r" values="7;20;20" keyTimes="0;1;1" dur="2.4s" repeatCount="indefinite"/><animate attributeName="opacity" values=".7;0;0" keyTimes="0;1;1" dur="2.4s" repeatCount="indefinite"/></circle>
{text(42, 46, label, 32, TEXT, SANS, 800, extra='letter-spacing="-.5"')}
{text(W, 44, sub, 13, MUTED, MONO, 500, "end", 'letter-spacing="1.5"')}
<path d="M0 66 Q55 58 110 66 T220 66 T330 66 T440 66 T550 66 T660 66 T770 66 T880 66" fill="none" stroke="{AMBER}" stroke-width="2.5" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" opacity=".85">
<animate attributeName="stroke-dashoffset" from="1" to="0" dur="1.4s" fill="freeze"/></path>
<path d="M0 66 Q55 58 110 66 T220 66 T330 66 T440 66 T550 66 T660 66 T770 66 T880 66" fill="none" stroke="{GREEN}" stroke-width="1" stroke-opacity=".6" stroke-dasharray="4 14"><animate attributeName="stroke-dashoffset" from="0" to="-36" dur="2s" repeatCount="indefinite"/></path>
"""
    save(f"sec-{slug}.svg", svg(W, H, body, label))


def about():
    W, H = 880, 250
    para = ("Crio produtos do banco de dados à interface, para web e mobile, com inteligência artificial aplicada. "
            "Tenho SaaS em produção, um deles com cliente ativo, e ensino quem está começando na área.")
    out = [f'<rect width="{W}" height="{H}" rx="16" fill="{PANEL}" stroke="{BORDER}"/>']
    for i, ln in enumerate(wrap(para, 52)):
        out.append(f'<g opacity="0">{text(32, 72 + i * 30, ln, 19, TEXT, SANS, 500)}<animate attributeName="opacity" from="0" to="1" dur=".5s" begin="{.2 + i * .3}s" fill="freeze"/></g>')
    out.append(text(32, 36, "QUEM SOU EU", 12, AMBER, MONO, 700, extra='letter-spacing="3"'))
    out.append(f'<rect x="32" y="190" width="0" height="4" rx="2" fill="{AMBER}"><animate attributeName="width" from="0" to="90" dur="1s" begin="1.2s" fill="freeze"/></rect>')
    out.append(text(32, 222, "Irati · Paraná", 14, MUTED, MONO, 500))
    tiles = [("Ciência da Computação", "Unicentro", AMBER), ("Pós em IA e em Cybersecurity", "Faculdade Iguaçu", GREEN),
             ("Docente no SENAI", "Desenvolvimento de Sistemas", MINT)]
    for i, (t, s, c) in enumerate(tiles):
        y = 28 + i * 72
        b = 0.4 + i * 0.3
        out.append(
            f'<g opacity="0"><rect x="520" y="{y}" width="340" height="62" rx="14" fill="{PANEL2}" stroke="{c}" stroke-opacity=".5"/>'
            f'<circle cx="552" cy="{y + 31}" r="14" fill="{c}" fill-opacity=".15" stroke="{c}"/><circle cx="552" cy="{y + 31}" r="5" fill="{c}"/>'
            f'{text(580, y + 28, t, 16, TEXT, SANS, 700)}{text(580, y + 48, s, 12.5, MUTED, MONO, 500)}'
            f'<animate attributeName="opacity" from="0" to="1" dur=".5s" begin="{b}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="30 0" to="0 0" dur=".6s" begin="{b}s" fill="freeze"/></g>'
        )
    save("about.svg", svg(W, H, "\n".join(out), "Sobre o Sandro"))


# ================================================================ produtos
def frame(W, H, color, kicker, name, status, uid):
    g = GREEN if status in ("EM PRODUÇÃO", "NO AR") else AMBER
    sw = len(status) * 7 + 32
    return [
        f'<defs><clipPath id="c{uid}"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
        f'<radialGradient id="gl{uid}" cx=".9" cy=".05" r=".9"><stop offset="0" stop-color="{color}" stop-opacity=".2"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="sw{uid}" x1="0" x2="1"><stop offset="0" stop-color="{color}" stop-opacity="0"/><stop offset=".5" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>',
        f'<rect width="{W}" height="{H}" rx="18" fill="{PANEL}"/><rect width="{W}" height="{H}" rx="18" fill="url(#gl{uid})"/>',
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{BORDER}"/>',
        f'<g clip-path="url(#c{uid})"><rect x="-200" y="{H-3}" width="200" height="3" fill="url(#sw{uid})"><animate attributeName="x" values="-200;{W};{W}" keyTimes="0;.6;1" dur="5s" repeatCount="indefinite"/></rect></g>',
        text(24, 36, kicker, 10.5, color, MONO, 700, extra='letter-spacing="2"'),
        text(24, 68, name, 27, TEXT, SANS, 800, extra='letter-spacing="-.5"'),
        f'<rect x="{W - sw - 18}" y="20" width="{sw}" height="22" rx="11" fill="{g}" fill-opacity=".12" stroke="{g}" stroke-opacity=".5"/>'
        f'<circle cx="{W - sw - 18 + 13}" cy="31" r="3.4" fill="{g}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        + text(W - sw - 18 + 22, 35.5, status, 10, g, MONO, 700, extra='letter-spacing="1"'),
    ]


def desc(x, y, s, n, size=13.5, lh=19, fill="#bcd0c3"):
    return "".join(text(x, y + i * lh, ln, size, fill) for i, ln in enumerate(wrap(s, n)))


def p_musical():
    W, H = 570, 310
    o = frame(W, H, AMBER, "SAAS · ESCOLAS DE MÚSICA", "Gestão Musical", "EM PRODUÇÃO", "m")
    o.append(desc(24, 98, "Alunos, turmas, agenda, financeiro e CRM. A confirmação de aula acontece no WhatsApp: o aluno responde e o sistema registra.", 36))
    c, _ = chips(24, 238, ["React", "TypeScript", "Supabase"], AMBER)
    o.append(c)
    o.append(text(24, 284, "Cliente ativo · musica.autobotize.com", 11.5, MUTED, MONO, 500))
    ph = f'<rect x="318" y="56" width="232" height="240" rx="24" fill="#0b141a" stroke="{BORDER}" stroke-width="1.5"/>'
    ph += f'<rect x="318" y="56" width="232" height="44" rx="24" fill="#1f2c34"/><rect x="318" y="78" width="232" height="22" fill="#1f2c34"/>'
    ph += f'<circle cx="344" cy="78" r="12" fill="{AMBER}" fill-opacity=".25" stroke="{AMBER}"/>' + text(364, 76, "Escola de Música", 12, "#e9edef", SANS, 700) + text(364, 91, "online", 10, "#8696a0", SANS)
    bub = [
        (0.04, 114, 120, "#202c33", 336, ["Olá! Sua aula de violão", "é amanhã, às 15h. Confirma?"], "#e9edef"),
        (0.30, 170, 86, "#005c4b", 450, ["Confirmo!"], "#e9edef"),
        (0.52, 210, 150, "#202c33", 336, ["Confirmado ✓", "Até amanhã, bons estudos!"], "#e9edef"),
    ]
    for show, y, w, bg, x, lines, fc in bub:
        h = 20 + 16 * len(lines)
        ww = max(w, max(len(l) for l in lines) * 6.4 + 24)
        xx = x if x < 400 else 534 - ww
        ph += (f'<g opacity="0"><rect x="{xx:.0f}" y="{y}" width="{ww:.0f}" height="{h}" rx="10" fill="{bg}"/>'
               + "".join(text(xx + 12, y + 20 + 16 * i, l, 11.5, fc, SANS) for i, l in enumerate(lines))
               + fade(show, 0.9, 11) + '</g>')
    ph += (f'<g opacity="0">{text(434, 284, "conversa ilustrativa", 10, "#8696a0", MONO, 500, "middle")}{fade(0.04, 0.9, 11)}</g>')
    o.append(ph)
    save("prod-musical.svg", svg(W, H, "\n".join(o), "Autobotize Gestão Musical"))


def p_clinicas():
    W, H = 300, 310
    o = frame(W, H, MINT, "SAAS · CLÍNICAS", "Gestão de Clínicas", "EM PRODUÇÃO", "c")
    o.append(desc(24, 96, "Agendamento online, prontuário, financeiro e IA aplicada, com cobrança recorrente pelo Stripe.", 34))
    rows = [("09:00", "Consulta confirmada", MINT), ("10:30", "Retorno agendado", GREEN), ("14:00", "Avaliação online", AMBER), ("16:00", "Horário livre", MUTED)]
    for i, (hh, lab, col) in enumerate(rows):
        y = 150 + i * 34
        s = 0.06 + i * 0.16
        o.append(text(24, y + 19, hh, 12, MUTED, MONO, 600))
        o.append(f'<rect x="72" y="{y}" width="204" height="26" rx="8" fill="{PANEL2}"/>')
        o.append(f'<g opacity="0"><rect x="72" y="{y}" width="204" height="26" rx="8" fill="{col}" fill-opacity=".2" stroke="{col}" stroke-opacity=".6"/>{text(84, y + 17.5, lab, 12, TEXT, SANS, 600)}{fade(s, 0.9, 9)}</g>')
    o.append(f'<g opacity="0"><rect x="72" y="282" width="204" height="22" rx="11" fill="{GREEN}" fill-opacity=".18" stroke="{GREEN}"/>{text(174, 297, "Lembrete enviado no WhatsApp ✓", 10.5, "#bff0cf", SANS, 700, "middle")}{fade(0.68, 0.9, 9)}</g>')
    save("prod-clinicas.svg", svg(W, H, "\n".join(o), "Autobotize Gestão de Clínicas"))


def p_cardapio():
    W, H = 288, 270
    o = frame(W, H, PINK, "SAAS · RESTAURANTES", "Cardápio 3D", "NO AR", "d")
    o.append(desc(24, 92, "O cliente vê o prato em 3D sobre a própria mesa. O cadastro é por foto e o pedido cai na cozinha.", 36, 12.5, 17))
    cx, cy = 144, 196
    o.append(f'<ellipse cx="{cx}" cy="{cy + 40}" rx="78" ry="13" fill="#000" opacity=".35"/>')
    steam = "".join(
        f'<path d="M{cx - 20 + i * 20} {cy - 14} q-8 -10 0 -20 t0 -20" fill="none" stroke="#ffffff" stroke-opacity=".35" stroke-width="2" stroke-linecap="round">'
        f'<animate attributeName="opacity" values="0;.6;0" dur="2.6s" begin="{i * .7}s" repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="translate" values="0 6;0 -8" dur="2.6s" begin="{i * .7}s" repeatCount="indefinite"/></path>' for i in range(3))
    plate = (
        f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="3.4s" repeatCount="indefinite"/>'
        f'<ellipse cx="{cx}" cy="{cy + 18}" rx="82" ry="27" fill="#d9cfc2"/><ellipse cx="{cx}" cy="{cy + 12}" rx="82" ry="27" fill="#f6efe6"/>'
        f'<ellipse cx="{cx}" cy="{cy + 12}" rx="58" ry="18" fill="#e9ded0"/>{steam}'
    )
    foods = [("#ef4444", 11), ("#22c55e", 9), (AMBER, 10), ("#f97316", 8)]
    for i, (col, r) in enumerate(foods):
        plate += (f'<circle r="{r}" fill="{col}"><animateMotion dur="7s" begin="{-i * 1.75}s" repeatCount="indefinite" '
                  f'path="M{cx + 34},{cy + 12} a34,11 0 1,1 -68,0 a34,11 0 1,1 68,0"/></circle>')
    plate += "</g>"
    o.append(plate)
    o.append(f'<g><rect x="196" y="144" width="64" height="24" rx="12" fill="{PINK}" fill-opacity=".18" stroke="{PINK}"/>{text(228, 160, "R$ 42,00", 11, "#ffd1e6", MONO, 700, "middle")}'
             f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="2.8s" repeatCount="indefinite"/></g>')
    save("prod-cardapio.svg", svg(W, H, "\n".join(o), "Autobotize Cardápio 3D"))


def p_tintalandia():
    W, H = 288, 270
    o = frame(W, H, BLUE, "LOJA · COLORIR", "Tintalândia", "NO AR", "t")
    o.append(desc(24, 92, "Livros de colorir e historinhas em PDF. Compra por Pix, boleto ou cartão e entrega por e-mail.", 36, 12.5, 17))
    pts = []
    for k in range(10):
        r = 46 if k % 2 == 0 else 20
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((144 + r * math.cos(a), 200 + r * math.sin(a)))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
    o.append(f'<rect x="70" y="140" width="148" height="116" rx="8" fill="#fbf6ea"/><path d="{d}" fill="none" stroke="#c9bfae" stroke-width="2" stroke-dasharray="4 4"/>')
    o.append(f'<path d="{d}" fill="{AMBER}" fill-opacity="0"><animate attributeName="fill-opacity" values="0;0;.55;.55;0" keyTimes="0;.55;.7;.92;1" dur="6s" repeatCount="indefinite"/></path>')
    o.append(f'<path d="{d}" fill="none" stroke="{PINK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">'
             f'<animate attributeName="stroke-dashoffset" values="1;0;0;0" keyTimes="0;.55;.92;1" dur="6s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="1;1;1;0" keyTimes="0;.55;.92;1" dur="6s" repeatCount="indefinite"/></path>')
    o.append(f'<g><path d="M0 0 L-4 -16 L4 -16 Z" fill="{PINK}"/><rect x="-4" y="-34" width="8" height="18" rx="2" fill="{AMBER}"/><rect x="-4" y="-34" width="8" height="4" fill="#f4c7c7"/>'
             f'<animateMotion dur="6s" repeatCount="indefinite" calcMode="linear" keyTimes="0;.55;1" keyPoints="0;1;1" path="{d}" rotate="0"/></g>')
    save("prod-tintalandia.svg", svg(W, H, "\n".join(o), "Tintalândia"))


def p_vita():
    W, H = 288, 270
    o = frame(W, H, GREEN, "APP · ROTINA", "Vita", "EM CONSTRUÇÃO", "v")
    o.append(desc(24, 92, "Organização da vida: agenda, tarefas, orçamentos e investimentos, com assistente de IA.", 36, 12.5, 17))
    cx, cy = 144, 204
    rings = [(56, GREEN, 82), (42, AMBER, 64), (28, MINT, 48)]
    for i, (r, col, pct) in enumerate(rings):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{PANEL2}" stroke-width="10"/>')
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100" transform="rotate(-90 {cx} {cy})">'
                 f'<animate attributeName="stroke-dashoffset" values="100;{100 - pct};{100 - pct};100" keyTimes="0;.35;.8;1" dur="5s" begin="{i * .3}s" repeatCount="indefinite" calcMode="spline" keySplines=".2 .7 .2 1;0 0 1 1;.5 0 .5 1"/></circle>')
    o.append(text(cx, cy + 5, "hoje", 12, "#cfe3d6", MONO, 700, "middle"))
    save("prod-vita.svg", svg(W, H, "\n".join(o), "Vita"))


def p_portfolio():
    W, H = 870, 150
    o = frame(W, H, AMBER, "SITE · MOVIMENTO NA ROLAGEM", "Portfólio", "NO AR", "p")
    o.append(desc(24, 92, "Site com animações guiadas pela rolagem, feito com React e GSAP e publicado no GitHub Pages.", 56))
    c, _ = chips(24, 116, ["React", "GSAP", "Vite"], AMBER)
    o.append(c)
    o.append('<defs><clipPath id="bw"><rect x="470" y="78" width="370" height="58" rx="8"/></clipPath></defs>')
    o.append(f'<rect x="470" y="52" width="370" height="86" rx="10" fill="{BG}" stroke="{BORDER}"/><circle cx="486" cy="65" r="3.5" fill="#ff5f57"/><circle cx="500" cy="65" r="3.5" fill="#febc2e"/><circle cx="514" cy="65" r="3.5" fill="#28c840"/>')
    o.append(text(826, 69, "sandroeduardo.autobotize.com", 9.5, MUTED, MONO, 500, "end"))
    cols = [AMBER, GREEN, MINT, PINK, BLUE, AMBER]
    blocks = "".join(f'<rect x="{486 + (i % 2) * 180}" y="{84 + (i // 2) * 44}" width="160" height="32" rx="8" fill="{cols[i % 6]}" fill-opacity=".22" stroke="{cols[i % 6]}" stroke-opacity=".6"/>' for i in range(8))
    o.append(f'<g clip-path="url(#bw)"><g>{blocks}<animateTransform attributeName="transform" type="translate" values="0 0;0 -100;0 -100;0 0" keyTimes="0;.45;.55;1" dur="7s" repeatCount="indefinite" calcMode="spline" keySplines=".5 0 .5 1;0 0 1 1;.5 0 .5 1"/></g></g>')
    o.append(f'<rect x="832" y="80" width="3" height="54" rx="1.5" fill="{PANEL2}"/><rect x="832" y="80" width="3" height="16" rx="1.5" fill="{AMBER}"><animate attributeName="y" values="80;118;118;80" keyTimes="0;.45;.55;1" dur="7s" repeatCount="indefinite"/></rect>')
    save("prod-portfolio.svg", svg(W, H, "\n".join(o), "Portfólio"))


# ================================================================ constelação
def constellation():
    W, H = 880, 330
    cx, cy = 440, 165
    clusters = [
        (30, 20, "FRONT-END", AMBER, ["React", "TypeScript", "JavaScript", "Tailwind", "GSAP", "HTML/CSS"]),
        (500, 20, "BACK-END", GREEN, ["Node.js", "Python", "PHP", "C#", ".NET", "APIs REST"]),
        (30, 190, "DADOS E IA", MINT, ["SQL", "PostgreSQL", "MySQL", "Supabase", "Redes neurais", "GANs", "n8n"]),
        (500, 190, "FERRAMENTAS", PINK, ["Git", "Docker", "Stripe", "JWT", "Vite"]),
    ]
    o = [f'<rect width="{W}" height="{H}" rx="16" fill="{PANEL}" stroke="{BORDER}"/>']
    for i, (x, y, title, col, labs) in enumerate(clusters):
        tx = x + 160 if x < 400 else x + 20
        ty = y + 20
        bend = -40 if y < 100 else 40
        o.append(f'<path d="M{cx},{cy} Q{(cx + tx) / 2},{(cy + ty) / 2 + bend} {tx},{ty + 4}" fill="none" stroke="{col}" stroke-opacity=".55" stroke-dasharray="4 8"><animate attributeName="stroke-dashoffset" from="0" to="{-48 if x < 400 else 48}" dur="3s" repeatCount="indefinite"/></path>')
        b = 0.2 + i * 0.25
        g = [f'<g opacity="0">{text(x, y + 22, title, 12, col, MONO, 700, extra="letter-spacing=" + chr(34) + "3" + chr(34))}']
        cxp, cyp = x, y + 40
        for lab in labs:
            ch, w = chip(cxp, cyp, lab, col, 12.5)
            if cxp + w > x + 340:
                cxp, cyp = x, cyp + 32
                ch, w = chip(cxp, cyp, lab, col, 12.5)
            g.append(ch)
            cxp += w + 8
        g.append(f'<animate attributeName="opacity" from="0" to="1" dur=".6s" begin="{b}s" fill="freeze"/></g>')
        o.append("".join(g))
    o.append(f'<circle cx="{cx}" cy="{cy}" r="46" fill="{BG}" stroke="{AMBER}" stroke-width="2"/><circle cx="{cx}" cy="{cy}" r="46" fill="none" stroke="{AMBER}"><animate attributeName="r" values="46;80;80" keyTimes="0;1;1" dur="3s" repeatCount="indefinite"/><animate attributeName="opacity" values=".6;0;0" keyTimes="0;1;1" dur="3s" repeatCount="indefinite"/></circle>')
    o.append(text(cx, cy - 2, "Full-", 17, AMBER, SANS, 800, "middle") + text(cx, cy + 18, "Stack", 17, AMBER, SANS, 800, "middle"))
    save("stack.svg", svg(W, H, "\n".join(o), "Tecnologias: front-end, back-end, dados e IA, ferramentas"))


# ================================================================ rodapé
def footer():
    W, H = 1200, 150
    hills = (
        f'<path d="{wave(W, 70, 14, 380, 0.2, H)}" fill="#12261b"><animateTransform attributeName="transform" type="translate" from="0 0" to="-{W} 0" dur="34s" repeatCount="indefinite"/></path>'
        f'<path d="{wave(W, 96, 10, 260, 2.0, H)}" fill="#0d1d15"><animateTransform attributeName="transform" type="translate" from="0 0" to="-{W} 0" dur="22s" repeatCount="indefinite"/></path>'
        f'<path d="{wave(W, 120, 7, 190, 3.6, H)}" fill="#09130e"><animateTransform attributeName="transform" type="translate" from="0 0" to="-{W} 0" dur="14s" repeatCount="indefinite"/></path>'
    )
    body = f"""
<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<g clip-path="url(#c)">{hills}</g>
{text(600, 52, "Obrigado pela visita. Vamos conversar?", 26, TEXT, SANS, 700, "middle")}
<rect x="540" y="64" width="0" height="3" rx="1.5" fill="{AMBER}"><animate attributeName="width" values="0;120;0" keyTimes="0;.5;1" dur="5s" repeatCount="indefinite"/><animate attributeName="x" values="600;540;600" keyTimes="0;.5;1" dur="5s" repeatCount="indefinite"/></rect>
"""
    save("footer.svg", svg(W, H, body, "Obrigado pela visita"))


if __name__ == "__main__":
    header()
    section("about", "Sobre mim", "QUEM EU SOU")
    section("products", "Produtos", "O QUE EU CONSTRUO")
    section("stack", "Ferramentas", "COM O QUE EU CONSTRUO")
    section("stats", "Atividade", "EM NÚMEROS")
    section("contact", "Contato", "VAMOS CONVERSAR")
    about()
    p_musical()
    p_clinicas()
    p_cardapio()
    p_tintalandia()
    p_vita()
    p_portfolio()
    constellation()
    footer()
