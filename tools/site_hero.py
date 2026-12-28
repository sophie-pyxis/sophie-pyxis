"""Draw the opening picture of the website repository: a night sky where each project is a star.

    python tools/site_hero.py <folder that holds all the clones>
"""

import random
import sys
from pathlib import Path

INK, BRASS, DIM, BONE, SOFT = "#08080A", "#C08F4E", "#7E5E33", "#EFECE6", "#A2A4AD"
# Name in each language, place, side of the label, and colour of the star.
STARS = [
    ("SOPA Ontology Graph", "SOPA Ontology Graph", 500, 92, "e", "#b8f5d0"),
    ("ADR Hub", "ADR Hub", 640, 168, "e", "#8fd3ff"),
    ("Architecture course", "Curso de arquitetura", 560, 262, "e", "#f6c177"),
    ("Azure references", "Referências Azure", 760, 78, "e", "#A78BFA"),
    ("Sales lakehouse", "Lakehouse de vendas", 850, 196, "e", "#5EEAD4"),
    ("Credit score", "Escore de crédito", 740, 300, "e", "#F472B6"),
    ("Discount test", "Teste de desconto", 930, 344, "e", "#f6c177"),
    ("Deforestation", "Desmatamento", 1000, 116, "e", "#b8f5d0"),
    ("Review stars", "Notas de avaliações", 950, 266, "e", "#8fd3ff"),
    ("LoL draft", "Draft do LoL", 620, 352, "e", "#A78BFA"),
    ("GRARED", "GRARED", 1072, 206, "e", "#F472B6"),
]
LINES = [(0, 1), (1, 2), (1, 3), (1, 4), (3, 7), (4, 8), (2, 5), (5, 8), (5, 9), (8, 6), (7, 10), (10, 8)]
WORDS = [
    ("Principal Data Architect", "The work, in the open", "Each star is an open project"),
    ("Principal Data Architect", "O trabalho, aberto", "Cada estrela é um projeto aberto"),
]


def draw(n: int) -> str:
    role, motto, key = WORDS[n]
    dice = random.Random(7)
    dust = "".join(
        f'<circle cx="{dice.randint(20, 1180)}" cy="{dice.randint(16, 404)}" r="{dice.choice([0.7, 0.9, 1.2])}" fill="{BONE}" opacity="{dice.choice([0.2, 0.35, 0.5])}"/>'
        for _ in range(90)
    )
    lines = "".join(
        f'<line x1="{STARS[a][2]}" y1="{STARS[a][3]}" x2="{STARS[b][2]}" y2="{STARS[b][3]}"/>' for a, b in LINES
    )
    stars = ""
    for i, star in enumerate(STARS):
        x, y, colour = star[2], star[3], star[5]
        stars += (
            f'<g class="s" style="animation-delay:-{i * 0.7:.1f}s"><circle cx="{x}" cy="{y}" r="15" fill="{colour}" opacity=".16"/>'
            f'<circle cx="{x}" cy="{y}" r="5" fill="{colour}"/></g>'
            f'<text x="{x + 14}" y="{y + 5}" class="n">{star[n]}</text>'
        )
    names = ", ".join(star[n] for star in STARS)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 420" role="img" aria-label="Sophie Pyxis. {motto}. {key}: {names}.">
<style>
.t{{font:italic 400 64px Didot,"Bodoni 72","Playfair Display",Georgia,serif;fill:{BONE}}}
.m{{font:italic 400 27px Didot,"Bodoni 72","Playfair Display",Georgia,serif;fill:{BRASS}}}
.r{{font:500 14px "Josefin Sans",Futura,"Segoe UI",sans-serif;letter-spacing:.24em;fill:{BRASS}}}
.k{{font:400 14px "Segoe UI",Helvetica,Arial,sans-serif;fill:{SOFT}}}
.n{{font:500 15px "Segoe UI",Helvetica,Arial,sans-serif;fill:{BONE};paint-order:stroke;stroke:{INK};stroke-width:5px}}
.l line{{stroke:{BRASS};stroke-width:1.2;stroke-dasharray:3 6;opacity:.6}}
.s{{animation:g 6s ease-in-out infinite}}@keyframes g{{50%{{opacity:.55}}}}
@media (prefers-reduced-motion:reduce){{.s{{animation:none}}}}
</style>
<rect width="1200" height="420" rx="18" fill="{INK}"/>
<rect x="10" y="10" width="1180" height="400" rx="12" fill="none" stroke="{DIM}" opacity=".55"/>
{dust}
<g class="l">{lines}</g>
{stars}
<text x="56" y="140" class="r">{role.upper()}</text>
<text x="52" y="212" class="t">Sophie Pyxis</text>
<text x="56" y="262" class="m">{motto}</text>
<line x1="56" y1="296" x2="176" y2="296" stroke="{BRASS}"/>
<text x="56" y="326" class="k">{key}</text>
</svg>
"""


if __name__ == "__main__":
    folder = Path(sys.argv[1]) / "sophie-pyxis.github.io" / "assets"
    folder.mkdir(exist_ok=True)
    for n, name in enumerate(("hero.svg", "hero.pt-BR.svg")):
        (folder / name).write_text(draw(n), encoding="utf-8")
