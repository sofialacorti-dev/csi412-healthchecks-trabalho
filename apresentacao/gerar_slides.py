"""Gera apresentacao.pptx do trabalho CSI412 (Healthchecks) — alvo: até 8 minutos.

Uso:  pip install python-pptx && python gerar_slides.py
"""

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

# ---------- Paleta ----------
BG = RGBColor(0x0F, 0x17, 0x2A)  # azul-marinho
CARD = RGBColor(0x1E, 0x29, 0x3B)
CARD2 = RGBColor(0x27, 0x34, 0x49)
GREEN = RGBColor(0x22, 0xC5, 0x5E)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)
RED = RGBColor(0xEF, 0x44, 0x44)
BLUE = RGBColor(0x38, 0xBD, 0xF8)
WHITE = RGBColor(0xF8, 0xFA, 0xFC)
MUTED = RGBColor(0x94, 0xA3, 0xB8)
GRAY = RGBColor(0x64, 0x74, 0x8B)
FONT = "Liberation Sans"
MONO = "Liberation Mono"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
W, H = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]
TOTAL = 11


# ---------- Helpers ----------
def rect(slide, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE, line=None):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = color
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1.5)
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.08
    return s


def text(slide, x, y, w, h, content, size=18, color=WHITE, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font=FONT, spacing=1.1):
    """content: str ou lista de linhas; cada linha pode ser str ou (str, dict)."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, Emu(0))
    raw = content if isinstance(content, list) else [content]
    lines = []
    for item in raw:
        ln, o = item if isinstance(item, tuple) else (item, {})
        parts = ln.split("\n")
        for j, part in enumerate(parts):
            oo = dict(o)
            if j < len(parts) - 1:
                oo["after"] = 0
            lines.append((part, oo))
    for i, (line, opts) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = opts.get("align", align)
        p.line_spacing = spacing
        p.space_after = Pt(opts.get("after", 6))
        r = p.add_run()
        r.text = line
        f = r.font
        f.name = opts.get("font", font)
        f.size = Pt(opts.get("size", size))
        f.bold = opts.get("bold", bold)
        f.color.rgb = opts.get("color", color)
    return tb


def bullets(slide, x, y, w, h, items, size=17, color=WHITE, dot=GREEN):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, Emu(0))
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(9)
        p.line_spacing = 1.1
        r0 = p.add_run()
        r0.text = "●  "
        r0.font.size = Pt(size - 6)
        r0.font.color.rgb = dot
        r0.font.name = FONT
        if isinstance(it, tuple):
            head, rest = it
            r1 = p.add_run()
            r1.text = head
            r1.font.bold = True
            r1.font.size = Pt(size)
            r1.font.color.rgb = color
            r1.font.name = FONT
            r2 = p.add_run()
            r2.text = rest
            r2.font.size = Pt(size)
            r2.font.color.rgb = MUTED
            r2.font.name = FONT
        else:
            r1 = p.add_run()
            r1.text = it
            r1.font.size = Pt(size)
            r1.font.color.rgb = color
            r1.font.name = FONT
    return tb


def base(num, section, title, subtitle=None, seconds=None, notes=""):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, W, H, BG)
    rect(s, 0, 0, Inches(0.12), H, GREEN)
    text(s, Inches(0.6), Inches(0.38), Inches(9), Inches(0.35), section.upper(),
         size=12, color=GREEN, bold=True)
    text(s, Inches(0.6), Inches(0.68), Inches(12), Inches(0.8), title, size=32, bold=True)
    if subtitle:
        text(s, Inches(0.6), Inches(1.38), Inches(12), Inches(0.5), subtitle, size=16, color=MUTED)
    # rodapé
    text(s, Inches(0.6), Inches(7.02), Inches(8), Inches(0.3),
         "CSI412 · Software Archaeology · Healthchecks", size=10, color=GRAY)
    text(s, Inches(11.2), Inches(7.02), Inches(1.6), Inches(0.3), f"{num:02d} / {TOTAL:02d}",
         size=10, color=GRAY, align=PP_ALIGN.RIGHT)
    if notes:
        tag = f"[~{seconds}s] " if seconds else ""
        s.notes_slide.notes_text_frame.text = tag + notes
    return s


def card(slide, x, y, w, h, title, body, accent=GREEN, title_size=17, body_size=14, fill=CARD):
    rect(slide, x, y, w, h, fill, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(slide, x, y + Inches(0.18), Inches(0.07), Inches(0.42), accent)
    text(slide, x + Inches(0.25), y + Inches(0.17), w - Inches(0.4), Inches(0.5), title,
         size=title_size, bold=True)
    text(slide, x + Inches(0.25), y + Inches(0.68), w - Inches(0.4), h - Inches(0.8), body,
         size=body_size, color=MUTED)


def pill(slide, x, y, w, label, color, h=Inches(0.42), size=13, txt=BG):
    p = rect(slide, x, y, w, h, color, MSO_SHAPE.ROUNDED_RECTANGLE)
    p.adjustments[0] = 0.5
    tf = p.text_frame
    tf.margin_left = tf.margin_right = Emu(0)
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    r = tf.paragraphs[0].add_run()
    r.text = label
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = txt
    r.font.name = FONT
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return p


def arrow(slide, x, y, w, h=Inches(0.35), color=GRAY):
    a = rect(slide, x, y, w, h, color, MSO_SHAPE.RIGHT_ARROW)
    return a


def code(slide, x, y, w, h, lines, size=13):
    rect(slide, x, y, w, h, RGBColor(0x0B, 0x11, 0x20), MSO_SHAPE.ROUNDED_RECTANGLE, line=CARD2)
    tb = slide.shapes.add_textbox(x + Inches(0.3), y + Inches(0.25), w - Inches(0.5), h - Inches(0.4))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, (ln, col) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(0)
        r = p.add_run()
        r.text = ln
        r.font.name = MONO
        r.font.size = Pt(size)
        r.font.color.rgb = col


# =====================================================================
# 1. CAPA
# =====================================================================
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, BG)
rect(s, 0, 0, Inches(0.12), H, GREEN)
# “batimento” decorativo
for i, (hh, col) in enumerate([(0.6, GREEN), (1.4, GREEN), (0.9, GREEN), (2.2, GREEN),
                                (0.5, GREEN), (1.6, AMBER), (0.3, RED), (0.3, RED)]):
    rect(s, Inches(9.4 + i * 0.42), Inches(3.4) - Inches(hh / 2), Inches(0.24), Inches(hh), col,
         MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, Inches(0.9), Inches(1.3), Inches(8), Inches(0.4),
     "CSI412 · ENGENHARIA DE SOFTWARE I · UFOP 2026/2", size=14, color=GREEN, bold=True)
text(s, Inches(0.9), Inches(1.9), Inches(8.5), Inches(1.0), "Software Archaeology", size=52, bold=True)
text(s, Inches(0.9), Inches(2.85), Inches(8.5), Inches(1.4),
     "Investigando e evoluindo o Healthchecks:\nsilenciamento programado de alertas (muted_until)",
     size=24, color=MUTED, spacing=1.15)
rect(s, Inches(0.9), Inches(4.65), Inches(1.2), Inches(0.06), GREEN)
text(s, Inches(0.9), Inches(4.95), Inches(8), Inches(1.2),
     [("Sofia Lacorti Oliveira", {"size": 20, "bold": True}),
      ("Maria Clara Rezende Dias", {"size": 20, "bold": True})])
text(s, Inches(0.9), Inches(6.3), Inches(11), Inches(0.4),
     "github.com/healthchecks/healthchecks  ·  v5.0.3  ·  BSD 3-clause", size=13, color=GRAY)
s.notes_slide.notes_text_frame.text = (
    "[~15s] Boa tarde! Somos Sofia e Maria Clara. Nosso trabalho de Software Archaeology analisou o "
    "Healthchecks, um software livre de monitoramento, e propôs e implementou uma pequena evolução nele."
)

# =====================================================================
# 2. O QUE É
# =====================================================================
s = base(2, "01 · Discovery", "O que é o Healthchecks?",
         "Monitoramento de cron jobs no modelo dead man's switch", 45,
         "Falhas em tarefas agendadas — backups, relatórios, renovação de certificado — costumam ser "
         "silenciosas. O Healthchecks inverte a lógica: o job manda um 'ping' (um curl no fim do script) "
         "e, se o ping NÃO chega dentro do Period + Grace Time, ele dispara alertas. Os estados são "
         "New, Up, Late e Down. É mantido principalmente por um desenvolvedor, Pēteris Caune, e existe "
         "como SaaS gratuito até 20 checks ou self-hosted.")
# fluxo
y = Inches(2.3)
boxes = [("Cron job / script", "backup, relatório,\nrenovação SSL", BLUE),
         ("Ping HTTP / e-mail", "curl -fsS …/ping/<uuid>", GREEN),
         ("Healthchecks", "avalia Period + Grace", GREEN),
         ("Alerta", "Slack, e-mail, Telegram,\nPagerDuty… (25+)", RED)]
bw, gap = Inches(2.65), Inches(0.5)
for i, (t, b, c) in enumerate(boxes):
    x = Inches(0.6) + i * (bw + gap)
    card(s, x, y, bw, Inches(1.65), t, b, accent=c, title_size=17, body_size=13)
    if i < 3:
        arrow(s, x + bw + Inches(0.08), y + Inches(0.65), gap - Inches(0.16))
text(s, Inches(0.6), Inches(4.25), Inches(6), Inches(0.4), "Estados de um check", size=16, bold=True)
for i, (lab, col) in enumerate([("NEW", GRAY), ("UP", GREEN), ("LATE", AMBER), ("DOWN", RED)]):
    pill(s, Inches(0.6) + i * Inches(1.45), Inches(4.75), Inches(1.25), lab, col,
         txt=WHITE if col in (GRAY, RED) else BG)
text(s, Inches(0.6), Inches(5.4), Inches(6), Inches(1.2),
     "“A failed cron job often has no immediate visible consequences and can go unnoticed "
     "for a long time.” — healthchecks.io", size=14, color=MUTED)
card(s, Inches(7.0), Inches(4.25), Inches(5.75), Inches(2.45), "Quem usa",
     "DevOps / SRE e sysadmins que operam servidores e automações.\n\n"
     "Persona Rafael (DevOps, fintech) e Persona Ana (dev solo, self-hosted) — "
     "ambas precisam saber rápido quando um job crítico falha.", accent=BLUE, body_size=14)

# =====================================================================
# 3. FUNCIONALIDADES E TECNOLOGIA
# =====================================================================
s = base(3, "01 · Discovery", "Funcionalidades e arquitetura",
         None, 30,
         "Rapidamente: recebe pings por HTTP e e-mail, tem dashboard ao vivo, API REST, 25+ integrações "
         "de alerta, gestão de equipe e 2FA. Por baixo é Python com Django 6.1, banco relacional e quatro "
         "processos: o servidor web, o sendalerts — que é o loop que detecta falhas —, o sendreports e o smtpd.")
card(s, Inches(0.6), Inches(1.6), Inches(6.0), Inches(5.1), "Principais funcionalidades",
     "", accent=GREEN)
bullets(s, Inches(0.9), Inches(2.3), Inches(5.5), Inches(4.3), [
    ("Pings ", "via HTTP e e-mail (SMTP embutido)"),
    ("Period + Grace ", "ou expressão cron (cronsim)"),
    ("25+ integrações ", "de alerta"),
    ("API REST ", "v1 / v2 / v3"),
    ("Dashboard e log ", "de eventos ao vivo"),
    ("Equipes, ", "acesso somente-leitura, WebAuthn 2FA"),
    ("Self-hosting ", "com Docker multi-arquitetura"),
], size=16)
card(s, Inches(6.9), Inches(1.6), Inches(5.85), Inches(2.2), "Stack",
     "Python 3.12+  ·  Django 6.1  ·  PostgreSQL / MySQL / SQLite\n"
     "pydantic  ·  cronsim  ·  fido2  ·  pycurl  ·  S3 opcional", accent=BLUE, body_size=15)
card(s, Inches(6.9), Inches(4.0), Inches(5.85), Inches(2.7), "Processos em produção",
     "", accent=AMBER)
for i, (n, d) in enumerate([("web", "gunicorn"), ("sendalerts", "loop de detecção"),
                            ("sendreports", "relatórios"), ("smtpd", "pings por e-mail")]):
    xx = Inches(7.15) + (i % 2) * Inches(2.8)
    yy = Inches(4.75) + (i // 2) * Inches(0.95)
    rect(s, xx, yy, Inches(2.6), Inches(0.8), CARD2, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, xx + Inches(0.2), yy + Inches(0.1), Inches(2.3), Inches(0.7),
         [(n, {"size": 15, "bold": True, "font": MONO, "after": 0}),
          (d, {"size": 12, "color": MUTED})])

# =====================================================================
# 4. EVOLUÇÃO HISTÓRICA
# =====================================================================
s = base(4, "02 · Processo", "Como o Healthchecks evoluiu",
         "Marcos extraídos do CHANGELOG.md e das tags do Git", 45,
         "Olhando o CHANGELOG identificamos três marcos. Na v2.0, em 2022, os corpos de ping passam a ser "
         "bytes e podem ir para S3, para não inchar o banco. Na v3.0, em 2023, o sendalerts passa a "
         "priorizar os canais mais rápidos e surge o uptime mensal. Na v5.0, em 2026, troca uWSGI por "
         "gunicorn — mudança que quebra setups, por isso o salto major —, e chegamos à v5.0.3, a versão "
         "que analisamos. Note o ritmo: quatro releases em uma semana — desenvolvimento incremental.")
ty = Inches(3.35)
rect(s, Inches(0.9), ty, Inches(11.6), Inches(0.08), CARD2)
miles = [
    ("2015", "Início", "Pēteris Caune cria o projeto\n(BSD 3-clause)", GRAY),
    ("v2.0 · 2022", "Escala de payloads", "Ping.body_raw + object\nstorage S3; Signal via\nJSON-RPC", BLUE),
    ("v3.0 · 2023", "Prioridade de alertas", "last_notify_duration:\ncanais rápidos primeiro;\nuptime mensal, timezone", AMBER),
    ("v5.0 · out/2026", "Runtime moderno", "uWSGI → gunicorn\n(bump major); minismtpd", GREEN),
    ("v5.0.3", "Versão analisada", "27/10/2026\n→ v5.1-dev na master", GREEN),
]
mw = Inches(2.32)
for i, (when, t, d, c) in enumerate(miles):
    cx = Inches(0.9) + i * mw + mw / 2
    rect(s, cx - Inches(0.17), ty - Inches(0.13), Inches(0.34), Inches(0.34), c, MSO_SHAPE.OVAL)
    text(s, cx - mw / 2, Inches(2.25), mw, Inches(0.4), when, size=15, bold=True, color=c,
         align=PP_ALIGN.CENTER)
    text(s, cx - mw / 2, Inches(2.65), mw, Inches(0.4), t, size=14, bold=True, align=PP_ALIGN.CENTER)
    rect(s, cx - mw / 2 + Inches(0.08), Inches(3.95), mw - Inches(0.16), Inches(1.2), CARD,
         MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, cx - mw / 2 + Inches(0.2), Inches(4.1), mw - Inches(0.4), Inches(1.1), d, size=13,
         color=MUTED, align=PP_ALIGN.CENTER)
text(s, Inches(0.9), Inches(5.85), Inches(11.6), Inches(0.9),
     [("v5.0 → v5.0.1 → v5.0.2 → v5.0.3 em ~1 semana: incrementos pequenos e frequentes, "
       "esquema evoluído por migrações Django.", {"size": 15, "color": WHITE})])

# =====================================================================
# 5. PROCESSO
# =====================================================================
s = base(5, "02 · Processo", "Processo de desenvolvimento",
         "Não segue Scrum nem Cascata — mas aplica práticas ágeis e de XP", 40,
         "O processo é centrado em um mantenedor — um modelo 'benevolent dictator'. Há integração contínua "
         "forte: testes em 4 bancos vezes 4 versões de Python, mypy e ruff. O CONTRIBUTING exige teste para "
         "toda mudança e prega 'simplicidade acima de esperteza' — práticas de XP. Um detalhe importante: "
         "os PRs estão desativados por causa de spam gerado por IA e há política anti-IA explícita. Por "
         "isso fizemos nossa evolução num fork próprio, sem submeter ao upstream.")
cw, ch = Inches(3.9), Inches(2.4)
cards5 = [
    ("Mantenedor central", "“Benevolent dictator”: @cuu508 revisa e integra.\nIssue antes de feature.", BLUE),
    ("CI no GitHub Actions", "Matriz 4 SGBDs × 4 versões de Python\n+ mypy + coverage + imagem Docker.", GREEN),
    ("Práticas de XP", "Teste obrigatório para bugfix/feature.\n“Prefer simplicity over cleverness.”", GREEN),
    ("Incremental", "Releases curtas, valor imediato no SaaS e no Docker.", AMBER),
    ("Reuso", "Django, cronsim, fido2…  e a classe base Transport para 25+ integrações.", AMBER),
    ("Política anti-IA", "PRs desativados por spam de IA.\n→ usamos fork próprio + PR interno.", RED),
]
for i, (t, b, c) in enumerate(cards5):
    x = Inches(0.6) + (i % 3) * (cw + Inches(0.18))
    y = Inches(1.95) + (i // 3) * (ch + Inches(0.2))
    card(s, x, y, cw, ch, t, b, accent=c, body_size=14)

# =====================================================================
# 6. REQUISITOS + UML
# =====================================================================
s = base(6, "03 · Requisitos  ·  04 · UML", "Requisitos e funcionamento interno",
         "Tudo rastreado até o código-fonte (hc/api/models.py, views.py, sendalerts.py)", 40,
         "Levantamos 4 requisitos funcionais, 4 não-funcionais e 4 user stories com cenários BDD, todos "
         "com evidência no código. Modelamos 5 diagramas UML. O mais importante para a nossa evolução é "
         "este fluxo: a cada 2 segundos o sendalerts procura checks vencidos, marca como down, cria um "
         "Flip, e o Flip.select_channels escolhe os canais que recebem o alerta. É exatamente nesse ponto "
         "que vamos intervir.")
card(s, Inches(0.6), Inches(1.95), Inches(4.3), Inches(4.75), "Levantamento", "", accent=GREEN)
bullets(s, Inches(0.9), Inches(2.65), Inches(3.9), Inches(4.0), [
    ("4 RF: ", "pings, estados/alertas, notificação multicanal, API REST"),
    ("4 RNF: ", "confiabilidade, segurança, armazenamento, manutenibilidade"),
    ("4 User Stories ", "com cenários BDD (Dado / Quando / Então)"),
    ("5 diagramas: ", "contexto, classes, pacotes, atividades, sequência"),
], size=15)
text(s, Inches(5.25), Inches(1.95), Inches(7.5), Inches(0.4),
     "Fluxo de detecção de falha (diagrama de sequência)", size=16, bold=True)
steps = [("sendalerts", "loop a cada 2s", AMBER),
         ("Check", "alert_after < now\n→ status = down", BLUE),
         ("Flip", "registra transição\nup → down", BLUE),
         ("select_channels()", "quais canais\nnotificar?", GREEN),
         ("Transport", "Slack, e-mail…\n+ Notification", RED)]
for i, (t, d, c) in enumerate(steps):
    y = Inches(2.5) + i * Inches(0.84)
    rect(s, Inches(5.25), y, Inches(7.5), Inches(0.7), CARD, MSO_SHAPE.ROUNDED_RECTANGLE,
         line=GREEN if t == "select_channels()" else None)
    rect(s, Inches(5.25), y, Inches(0.1), Inches(0.7), c)
    text(s, Inches(5.55), y, Inches(3.0), Inches(0.7), t, size=15, bold=True, font=MONO,
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, Inches(8.6), y, Inches(4.0), Inches(0.7), d.replace("\n", " "), size=13, color=MUTED,
         anchor=MSO_ANCHOR.MIDDLE)
text(s, Inches(5.25), Inches(6.72), Inches(7.5), Inches(0.3),
     "↑ ponto de intervenção da nossa evolução", size=12, color=GREEN, bold=True)

# =====================================================================
# 7. PROBLEMA
# =====================================================================
s = base(7, "05 · Evolução", "O problema que encontramos",
         "Manutenção planejada × pausa manual", 40,
         "Hoje, se eu vou reiniciar um servidor ou migrar um banco, só tenho duas opções. Ou deixo o check "
         "ativo e recebo alertas falsos — e a equipe se acostuma a ignorar alertas. Ou uso o pause, que é "
         "manual e por tempo indeterminado — e se eu esquecer de dar resume, o check fica pausado para "
         "sempre. Ironicamente, isso recria a falha silenciosa que o Healthchecks existe para evitar. "
         "Confirmamos no código: a classe Check não tem nenhum campo de expiração de pausa.")
card(s, Inches(0.6), Inches(2.1), Inches(5.9), Inches(3.0), "Opção A · Deixar ativo",
     "Janela de manutenção → ping atrasa → DOWN\n\n→ Alertas falsos (falso positivo)\n"
     "→ Fadiga de alertas: a equipe aprende a ignorar", accent=AMBER, body_size=16)
card(s, Inches(6.85), Inches(2.1), Inches(5.9), Inches(3.0), "Opção B · pause / resume",
     "Manual, binário e sem prazo\n\n→ Esqueceu o resume? Check pausado para sempre\n"
     "→ Falha silenciosa — o que o sistema deveria evitar", accent=RED, body_size=16)
rect(s, Inches(0.6), Inches(5.4), Inches(12.15), Inches(1.3), CARD2, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, Inches(0.9), Inches(5.5), Inches(11.6), Inches(1.1),
     [("Evidência no código", {"size": 14, "bold": True, "color": GREEN}),
      ("hc/api/models.py — Check não possui campo de expiração  ·  hc/api/views.py (pause/resume) — "
       "operações estritamente manuais", {"size": 14, "color": MUTED, "font": MONO})])

# =====================================================================
# 8. PROPOSTA / MVP
# =====================================================================
s = base(8, "05 · Evolução", "Proposta: silenciamento programado",
         "muted_until — “silenciar até” uma data/hora, com expiração automática", 45,
         "Nossa proposta: um campo muted_until no Check. Enquanto ele estiver no futuro, o check continua "
         "recebendo pings e mudando de estado normalmente, mas não envia notificações. Quando o prazo "
         "vence, volta sozinho — sem intervenção humana. Isso também permite automação: um pipeline de "
         "deploy pode silenciar 30 minutos antes de começar. No MVP ficaram de fora janelas recorrentes e "
         "a interface visual — seguindo a filosofia de simplicidade do projeto.")
# linha do tempo do mute
tx, tw = Inches(0.9), Inches(11.6)
rect(s, tx, Inches(2.6), tw, Inches(0.5), CARD2, MSO_SHAPE.ROUNDED_RECTANGLE)
rect(s, tx + Inches(2.6), Inches(2.6), Inches(5.2), Inches(0.5), AMBER, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, tx + Inches(2.6), Inches(2.6), Inches(5.2), Inches(0.5), "muted_until > now()  →  alertas suprimidos",
     size=14, bold=True, color=BG, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, tx, Inches(2.6), Inches(2.6), Inches(0.5), "alertas normais", size=13, color=MUTED,
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, tx + Inches(7.8), Inches(2.6), Inches(3.8), Inches(0.5), "volta sozinho ✓", size=13,
     bold=True, color=GREEN, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, tx + Inches(2.0), Inches(3.2), Inches(1.4), Inches(0.4), "POST /mute", size=12, color=MUTED,
     align=PP_ALIGN.CENTER, font=MONO)
text(s, tx + Inches(7.1), Inches(3.2), Inches(1.4), Inches(0.4), "expira", size=12, color=MUTED,
     align=PP_ALIGN.CENTER, font=MONO)
cw = Inches(3.9)
card(s, Inches(0.6), Inches(3.9), cw, Inches(2.8), "MVP entrega",
     "• Campo muted_until no Check\n• Método is_muted()\n• Supressão em select_channels()\n"
     "• Endpoint POST …/mute\n• Testes automatizados", accent=GREEN, body_size=14)
card(s, Inches(0.6) + cw + Inches(0.22), Inches(3.9), cw, Inches(2.8), "Benefícios",
     "• Zero alertas falsos em manutenção\n• Zero checks esquecidos pausados\n"
     "• Automatizável em CI/CD\n• Não altera pause / resume", accent=BLUE, body_size=14)
card(s, Inches(0.6) + 2 * (cw + Inches(0.22)), Inches(3.9), cw, Inches(2.8), "Fora do MVP",
     "• Janelas recorrentes\n  (ex.: todo domingo 3h)\n• UI de calendário no dashboard\n"
     "• Evento de mute no log\n\nPrioridade: ALTA", accent=GRAY, body_size=14)

# =====================================================================
# 9. IMPLEMENTAÇÃO
# =====================================================================
s = base(9, "06 · Implementação", "Implementação no fork",
         "Branch feat/scheduled-mute  ·  PR #1 em sofialacorti-dev/healthchecks", 50,
         "Implementamos no nosso fork. São 5 arquivos e cerca de 150 linhas: o campo e o método is_muted no "
         "modelo, uma migração que adiciona a coluna anulável — retrocompatível —, o endpoint /mute que "
         "recebe os minutos, e o coração da mudança: duas linhas em Flip.select_channels que retornam lista "
         "vazia se o check está silenciado. Escrevemos 6 testes novos — ativação, limpeza, entrada "
         "inválida, permissão e, principalmente, supressão e retomada automática. Rodando junto com os "
         "testes existentes de pause, resume e sendalerts: 36 testes, todos passando.")
code(s, Inches(0.6), Inches(1.95), Inches(7.0), Inches(2.55), [
    ("# hc/api/models.py", GRAY),
    ("muted_until = models.DateTimeField(null=True, blank=True)", WHITE),
    ("", WHITE),
    ("def is_muted(self, *, at=None) -> bool:", BLUE),
    ("    if self.muted_until is None: return False", WHITE),
    ("    return self.muted_until > (at or now())", WHITE),
    ("", WHITE),
    ("# Flip.select_channels()", GRAY),
    ("if self.owner.is_muted():", GREEN),
    ("    return []   # não notifica durante a janela", GREEN),
], size=12)
code(s, Inches(0.6), Inches(4.7), Inches(7.0), Inches(2.0), [
    ("$ curl -X POST …/api/v3/checks/<uuid>/mute \\", WHITE),
    ("       -d '{\"minutes\": 30}'", WHITE),
    ("", WHITE),
    ("minutes > 0  →  muted_until = now + 30 min", MUTED),
    ("minutes = 0  →  limpa o silenciamento", MUTED),
    ("inválido → 400   ·   outro projeto → 403", MUTED),
], size=12)
card(s, Inches(7.9), Inches(1.95), Inches(4.85), Inches(2.3), "5 arquivos · +150 linhas",
     "models.py · views.py · urls.py\nmigrations/0124_check_muted_until.py\ntests/test_mute.py (6 testes)",
     accent=BLUE, body_size=14)
rect(s, Inches(7.9), Inches(4.45), Inches(4.85), Inches(2.25), RGBColor(0x0B, 0x11, 0x20),
     MSO_SHAPE.ROUNDED_RECTANGLE, line=GREEN)
text(s, Inches(8.2), Inches(4.6), Inches(4.4), Inches(2.0),
     [("Ran 36 tests in 0.592s", {"size": 16, "font": MONO, "color": WHITE}),
      ("OK", {"size": 34, "bold": True, "font": MONO, "color": GREEN}),
      ("test_mute + test_pause + test_resume\n+ test_sendalerts — sem regressões",
       {"size": 12, "color": MUTED})])

# =====================================================================
# 10. ÉTICA + IA
# =====================================================================
s = base(10, "07 · Ética  ·  08 · IA", "Ética e uso de IA",
         None, 35,
         "Três reflexões éticas. Privacidade: o corpo do ping pode conter logs com tokens e dados pessoais "
         "— LGPD. Confiabilidade: num monitor, um bug vira falso negativo — inclusive na nossa evolução, se "
         "o mute nunca expirasse; por isso testamos a expiração. E integridade: respeitar a política anti-IA "
         "do projeto. Sobre IA no nosso trabalho: usamos a IA Gemini 4 Neon como apoio "
         "para analisar o projeto, entender como funciona a ferramenta e traduzir funcionalidades, "
         "registramos tudo no ia.md, e a regra foi nenhuma afirmação sem conferência no código ou em teste real.")
cw = Inches(3.9)
for i, (t, b, c) in enumerate([
    ("Privacidade", "Corpos de ping podem conter tokens e dados pessoais (LGPD/GDPR).\n"
                    "→ minimização, retenção limitada, HTTPS.", BLUE),
    ("Confiabilidade", "Bug em monitor = falso negativo silencioso.\n"
                       "→ um mute que nunca expira seria grave: testamos a expiração.", AMBER),
    ("Integridade", "Respeitar a política anti-IA do upstream.\n"
                    "→ nada submetido ao projeto original.", RED),
]):
    card(s, Inches(0.6) + i * (cw + Inches(0.22)), Inches(1.75), cw, Inches(2.75), t, b, accent=c,
         body_size=15)
rect(s, Inches(0.6), Inches(4.75), Inches(12.15), Inches(1.95), CARD, MSO_SHAPE.ROUNDED_RECTANGLE)
rect(s, Inches(0.6), Inches(4.93), Inches(0.07), Inches(0.42), GREEN)
text(s, Inches(0.85), Inches(4.9), Inches(11.5), Inches(0.5), "Uso de IA no trabalho (ia.md)",
     size=17, bold=True)
bullets(s, Inches(0.85), Inches(5.55), Inches(5.6), Inches(1.6), [
    ("Ferramenta: ", "Gemini 4 Neon"),
    ("Apoio em: ", "análise do projeto, funcionamento e tradução"),
], size=14)
bullets(s, Inches(6.6), Inches(5.55), Inches(6.0), Inches(1.6), [
    ("Regra: ", "nenhuma afirmação sem conferir no código ou teste"),
    ("Transparência: ", "registro atualizado em ia.md"),
], size=14)

# =====================================================================
# 11. EVOLUÇÃO DO TRABALHO + CONCLUSÃO
# =====================================================================
s = base(11, "Conclusão", "Nossa jornada e aprendizados",
         None, 30,
         "Resumindo nossa jornada: começamos em novembro com a estrutura e a investigação inicial, "
         "depois processo, requisitos e UML, a proposta, e em dezembro a implementação com PR no fork. "
         "O principal aprendizado: entender um sistema real exige ler código, histórico e processo — e uma "
         "mudança pequena, de cerca de 150 linhas, só é segura quando você sabe exatamente onde intervir e "
         "tem testes que provam. Obrigada! Ficamos à disposição para perguntas.")
journey = [("Nov/26", "Estrutura do repo\n+ Discovery", GRAY),
           ("", "Processo\n+ Requisitos (BDD)", BLUE),
           ("", "UML\n(5 diagramas)", BLUE),
           ("", "Proposta\nmuted_until + MVP", AMBER),
           ("Dez/26", "Implementação\n36 testes + PR #1", GREEN)]
jw = Inches(2.3)
for i, (when, t, c) in enumerate(journey):
    x = Inches(0.6) + i * (jw + Inches(0.16))
    rect(s, x, Inches(1.75), jw, Inches(1.35), CARD, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, x, Inches(1.75), jw, Inches(0.08), c)
    text(s, x + Inches(0.15), Inches(1.95), jw - Inches(0.3), Inches(1.1),
         t, size=14, bold=True, align=PP_ALIGN.CENTER)
    if when:
        text(s, x, Inches(3.15), jw, Inches(0.3), when, size=11, color=MUTED, align=PP_ALIGN.CENTER)
bullets(s, Inches(0.6), Inches(3.75), Inches(7.6), Inches(3.0), [
    ("Arqueologia ", "= código + histórico + processo + comunidade"),
    ("Mudança pequena, ", "impacto real: ~150 linhas resolvem um risco operacional"),
    ("Testes ", "são a prova — não a opinião (nem a IA)"),
    ("Respeitar ", "as regras da comunidade open source"),
], size=17)
rect(s, Inches(8.6), Inches(3.75), Inches(4.15), Inches(2.95), GREEN, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, Inches(8.8), Inches(3.95), Inches(3.75), Inches(2.6),
     [("Obrigada!", {"size": 38, "bold": True, "color": BG}),
      ("Perguntas?", {"size": 22, "color": BG, "after": 18}),
      ("github.com/sofialacorti-dev/\ncsi412-healthchecks-trabalho", {"size": 12, "color": BG, "font": MONO})])

out = "apresentacao.pptx"
prs.save(out)
print("ok ->", out)
