"""Builds the framework pages from the HTML fragments in src/<lang>/.

    python src/build.py

Each fragment holds only the body of a page; this script adds the head, the header, the
phase navigation and the footer (taken from the home page of the same language).
"""
import io
import json
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent
SITE = SRC.parent
BASE = "https://competition-embedded-framework.github.io"
PLUGIN = "https://github.com/competition-embedded-framework/edf-plugin"

LANGS = {
    "pt": dict(
        html_lang="pt-BR", home="/pt/", home_file="pt/index.html", root="/pt/framework/", phase_dir="fase-{n}",
        kicker="Framework de projeto de sistemas embarcados", phase_word="Fase", overview="Visão geral",
        prev="Anterior", next="Próxima", back="← Início", nav_label="Fases do framework", lang_label="Idioma",
        overview_page=dict(
            title="O framework em detalhe: sete fases para projetar a eletrônica de uma equipe de competição",
            desc="Explicação completa do framework de projeto de sistemas embarcados (EDF) para equipes de competição: escopo, sete fases, critérios de transição, matriz de rastreabilidade, registros de decisão e adaptação ao tamanho da equipe.",
            h1="O framework em detalhe",
            lead="O que é, como as sete fases se encaixam e quais regras valem do começo ao fim do projeto. Cada fase tem a sua própria página, com o passo a passo completo."),
        phases=[
            ("Pré-requisitos", "Decidir o que o sistema precisa fazer e em que condições, antes de escolher qualquer componente.",
             "Fase 1 do framework: como levantar e escrever os requisitos da eletrônica de uma equipe de competição, do regulamento à matriz de rastreabilidade. Passo a passo, documentos e critério de transição."),
            ("Arquitetura e topologia", "Decidir quais módulos existem, onde ficam e como conversam entre si.",
             "Fase 2 do framework: arquitetura funcional e física, comparação de alternativas, interfaces, dicionário de dados e orçamentos técnicos. Passo a passo, documentos e critério de transição."),
            ("Hardware e firmware", "Transformar cada módulo em uma placa e um firmware, verificados na bancada.",
             "Fase 3 do framework: seleção de componentes, esquemático, layout, montagem e primeira energização, arquitetura do firmware e verificação do módulo. Passo a passo, documentos e critério de transição."),
            ("Software e IHM", "Projetar o que o piloto ou operador vê e o software que a equipe de apoio usa.",
             "Fase 4 do framework: projeto centrado no usuário para a interface do piloto e o software da equipe de apoio, formato de dados, verificação e avaliação com usuários."),
            ("Alimentação elétrica", "Definir de onde vem a energia, como é distribuída e protegida e por quanto tempo dura.",
             "Fase 5 do framework: inventário de cargas, distribuição e proteção, dimensionamento de fusíveis e condutores, autonomia da bateria e lista de fios."),
            ("Validação", "Comprovar, por ensaios planejados, que o sistema integrado atende a cada requisito.",
             "Fase 6 do framework: plano e relatório de verificação (DVP&R), ensaios de robustez, injeção de falhas, não conformidades e indicadores de cobertura."),
            ("Documentação técnica", "Conferir, organizar e completar a documentação para quem opera e para a próxima gestão.",
             "Fase 7 do framework: linha de base do ciclo, manual técnico, guia de integração de novos membros, lições aprendidas e teste de transmissibilidade."),
        ],
    ),
}


def shell(lang, path, other, title, desc, kicker, h1, lead, body, nav, ld):
    t = LANGS[lang]
    home = io.open(SITE / t["home_file"], encoding="utf-8").read()
    brand = re.search(r'<svg viewBox="0 0 32 32".*?</svg>', home, re.S).group(0)
    footer = re.search(r"<footer>.*?</footer>", home, re.S).group(0)
    alt = "".join(f'<link rel="alternate" hreflang="{LANGS[l]["html_lang"]}" href="{BASE}{p}">\n' for l, p in other.items())
    return f'''<!DOCTYPE html>
<html lang="{t["html_lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{BASE}{path}">
{alt}<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Competition Embedded Framework">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{BASE}{path}">
<meta name="twitter:card" content="summary">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
</head>
<body>
<div class="wrap">

<header class="top">
  <a class="brand" href="{t["home"]}">
    {brand}
    Competition Embedded Framework
  </a>
  <nav class="lang" aria-label="{t["lang_label"]}"><strong>{"Português" if lang == "pt" else "English"}</strong></nav>
</header>

<main class="doc">
<div class="hero">
  <p class="kicker">{kicker}</p>
  <h1>{h1}</h1>
  <p class="lead">{lead}</p>
</div>
{nav}
{body}
{nav}
<p class="backhome"><a href="{t["home"]}">{t["back"]}</a></p>
</main>

{footer}

</div>
<script src="/profile.js" defer></script>
</body>
</html>
'''


def phase_nav(lang, current):
    t = LANGS[lang]
    items = [f'<a href="{t["root"]}"{" aria-current=\"page\"" if current == 0 else ""}>{t["overview"]}</a>']
    for i, (name, _, _) in enumerate(t["phases"], 1):
        cur = ' aria-current="page"' if current == i else ""
        items.append(f'<a href="{t["root"]}{t["phase_dir"].format(n=i)}/"{cur}><b>{i}</b> {name}</a>')
    return f'<nav class="phase-nav" aria-label="{t["nav_label"]}">{"".join(items)}</nav>'


def build(lang):
    t = LANGS[lang]
    out = []
    frag = lambda name: io.open(SRC / lang / name, encoding="utf-8").read().replace("{PLUGIN}", PLUGIN).replace("{ROOT}", t["root"])
    p = t["overview_page"]
    ld = {"@context": "https://schema.org", "@type": "TechArticle", "headline": p["h1"], "description": p["desc"],
          "inLanguage": t["html_lang"], "author": [{"@type": "Person", "name": "Calebe Mignella Gutirrez"}, {"@type": "Person", "name": "Rodrigo Massao Tibana"}]}
    html = shell(lang, t["root"], {lang: t["root"]}, p["title"], p["desc"], t["kicker"], p["h1"], p["lead"], frag("overview.html"), phase_nav(lang, 0), ld)
    out.append((t["root"], html))
    n = len(t["phases"])
    for i, (name, lead, desc) in enumerate(t["phases"], 1):
        path = f'{t["root"]}{t["phase_dir"].format(n=i)}/'
        title = f'{t["phase_word"]} {i}: {name} | EDF'
        prev = f'{t["root"]}{t["phase_dir"].format(n=i - 1)}/' if i > 1 else t["root"]
        prev_name = f'{t["phase_word"]} {i - 1}: {t["phases"][i - 2][0]}' if i > 1 else t["overview"]
        pager = f'<p class="pager"><a href="{prev}">← {prev_name}</a>'
        if i < n:
            pager += f'<a href="{t["root"]}{t["phase_dir"].format(n=i + 1)}/">{t["phase_word"]} {i + 1}: {t["phases"][i][0]} →</a>'
        pager += "</p>"
        ld = {"@context": "https://schema.org", "@type": "TechArticle", "headline": f'{t["phase_word"]} {i}: {name}', "description": desc,
              "inLanguage": t["html_lang"], "isPartOf": {"@type": "TechArticle", "url": BASE + t["root"]}}
        html = shell(lang, path, {lang: path}, title, desc, f'{t["kicker"]} · {t["phase_word"]} {i} de {n}' if lang == "pt" else f'{t["kicker"]} · {t["phase_word"]} {i} of {n}',
                     f'{t["phase_word"]} {i}: {name}', lead, frag(f"phase-{i}.html") + pager, phase_nav(lang, i), ld)
        out.append((path, html))
    for path, html in out:
        f = SITE / path.strip("/") / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        io.open(f, "w", encoding="utf-8", newline="\n").write(html)
        print(f.relative_to(SITE), len(html))


if __name__ == "__main__":
    for lang in LANGS:
        build(lang)
