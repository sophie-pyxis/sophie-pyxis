"""One standard for the READMEs of every repository: the same buttons at the top, the same way out at the bottom.

    python tools/standard.py <folder that holds all the clones>

Texts, topics and links live in projects.json. The buttons and the dividing line are drawn here, into assets/house/, and
every README shows them from this repository, so a change of look is one push. Running it twice changes nothing.
The repository of the website, sophie-pyxis.github.io, keeps its own look and is never written here.
"""

import json
import re
import sys
import unicodedata
from html import escape
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
PROJECTS = json.loads((HERE / "projects.json").read_text(encoding="utf-8"))
OWNER = "https://github.com/sophie-pyxis"
SITE = "https://sophie-pyxis.github.io"
RAW = "https://raw.githubusercontent.com/sophie-pyxis"
LINKEDIN = "https://www.linkedin.com/in/sophie-pyxis/"
FILES = ("README.md", "README.pt-BR.md")
HOUSE = HERE.parent / "assets" / "house"
# The palette of the house: ground, letters, copper line. The same values as in plate.py.
DARK, LETTER, LINE = "0b0a09", "fdba74", "f97316"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def draw(name: str, svg: str) -> str:
    """Write a small picture of the house and return its public address."""
    HOUSE.mkdir(parents=True, exist_ok=True)
    (HOUSE / name).write_text(svg + "\n", encoding="utf-8")
    return f"{RAW}/sophie-pyxis/main/assets/house/{name}"


def button(label: str) -> str:
    """Address of a button: a dark plate with a copper line, a rhombus and letters of equal width."""
    words, wide = label.upper(), round(len(label) * 7.7)
    name = unicodedata.normalize("NFKD", label.lower()).encode("ascii", "ignore").decode()
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{wide + 43}" height="28" role="img" aria-label="{escape(label, quote=True)}">'
        f'<rect x=".5" y=".5" width="{wide + 42}" height="27" rx="3" fill="#{DARK}" stroke="#{LINE}" stroke-opacity=".6"/>'
        f'<path d="M16 10.5l3.5 3.5-3.5 3.5-3.5-3.5z" fill="none" stroke="#{LINE}"/>'
        f'<text x="29" y="18" textLength="{wide}" font-family="{MONO}" font-size="11.5" font-weight="600" fill="#{LETTER}">{escape(words)}</text></svg>'
    )
    return draw(re.sub(r"[^a-z0-9]+", "-", name).strip("-") + ".svg", svg)


def divider() -> str:
    """The line with a rhombus that stands between two parts, as on the pages."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 24" width="840" height="24" role="presentation">'
        f'<linearGradient id="a"><stop stop-color="#{LINE}" stop-opacity="0"/><stop offset="1" stop-color="#{LINE}"/></linearGradient>'
        f'<linearGradient id="b"><stop stop-color="#{LINE}"/><stop offset="1" stop-color="#{LINE}" stop-opacity="0"/></linearGradient>'
        '<rect x="0" y="11.5" width="406" height="1" fill="url(#a)"/><rect x="434" y="11.5" width="406" height="1" fill="url(#b)"/>'
        f'<path d="M420 7l5 5-5 5-5-5z" fill="none" stroke="#{LINE}" stroke-width="1.2"/></svg>'
    )
    return f'<img src="{draw("divider.svg", svg)}" width="100%" alt="">'


def badge(label: str, link: str, image: str = "") -> str:
    return f"[![{label}]({image or button(label)})]({link})"


def repaint(text: str) -> str:
    """Buttons written by hand get the look of the house too; their words and links stay."""
    old = r"\[!\[([^\]]+)\]\(https://(?:img\.shields\.io|custom-icon-badges\.demolab\.com)/badge/[^)]*\)\]\(([^)]*)\)"
    text = re.sub(old, lambda m: badge(m[1], m[2]), text)
    # Names of tools keep their coloured logo; only the ground changes.
    return re.sub(r"(https://(?:img\.shields\.io|custom-icon-badges\.demolab\.com)/[^)\s]*?)14181b", rf"\g<1>{DARK}", text)


def block(text: str, name: str, body: str, before: str) -> str:
    """Put the block in its place, or replace the one that is there."""
    whole = f"<!-- portfolio:{name} -->\n{body}\n<!-- /portfolio:{name} -->"
    old = re.compile(rf"<!-- portfolio:{name} -->.*?<!-- /portfolio:{name} -->", re.S)
    if old.search(text):
        return old.sub(lambda _: whole, text)
    at = re.search(before, text, re.M)
    assert at, f"no place for {name}"
    return f"{text[: at.start()]}{whole}\n\n{text[at.start() :]}"


def hero(root: Path, repo: str, n: int) -> tuple[str, str]:
    """Address and description of the first picture of a README."""
    text = (root / repo / FILES[n]).read_text(encoding="utf-8")
    found = re.search(r"!\[([^\]]*)\]\(([^)\s]+\.svg)\)", text)
    assert found and (root / repo / found[2]).is_file(), repo
    return f"{RAW}/{repo}/main/{found[2]}", found[1].replace('"', "&quot;")


def page(repo: str, n: int) -> str:
    return f"{SITE}/{repo}/" + ("pt/" if n else "")


def code(repo: str, n: int) -> str:
    return f"{OWNER}/{repo}" + ("/blob/main/README.pt-BR.md" if n else "")


def top(repo: str, n: int) -> str:
    course = repo == "sopa-architecture-formation"
    first = (("Open the course", "Abrir o curso") if course else ("Interactive page", "Página interativa"))[n]
    other = ("Em português", "In English")[n]
    row = [
        badge(first, page(repo, n)),
        badge(other, page(repo, 1 - n)),
    ]
    if PROJECTS[repo]["badge"] == "tests":
        label = ("tests", "testes")[n]
        image = f"https://img.shields.io/github/actions/workflow/status/sophie-pyxis/{repo}/ci.yml?branch=main&style=for-the-badge&label={label}&labelColor={DARK}"
        row.append(badge(label.capitalize(), f"{OWNER}/{repo}/actions/workflows/ci.yml", image))
    else:
        label = ("version", "versão")[n]
        image = f"https://img.shields.io/github/v/release/sophie-pyxis/{repo}?style=for-the-badge&label={quote(label)}&labelColor={DARK}&color=c2410c"
        row.append(badge(label.capitalize(), f"{OWNER}/{repo}/releases", image))
    row.append(badge(("Free to study", "Livre para estudar")[n] if course else ("MIT licence", "Licença MIT")[n], "LICENSE"))
    return "\n".join(row) + f"\n\n{divider()}"


def bottom(root: Path, repo: str, n: int) -> str:
    cells = []
    for near in PROJECTS[repo]["near"]:
        picture, words = hero(root, near, n)
        name = PROJECTS[near]["name"][n]
        cells.append(
            f'<td width="33%" valign="top"><a href="{code(near, n)}"><img src="{picture}" width="100%" alt="{words}"></a><br><b><a href="{code(near, n)}">{name}</a></b></td>'
        )
    title = ("More from this portfolio", "Mais deste portfólio")[n]
    profile = f"{OWNER}#featured-projects" if not n else f"{OWNER}/sophie-pyxis/blob/main/README.pt-BR.md#projetos-em-destaque"
    links = " · ".join(
        [
            f"[{('All projects', 'Todos os projetos')[n]}]({profile})",
            f"[{('Website', 'Site')[n]}]({SITE}/{'?lang=pt' if n else ''})",
            f"[LinkedIn]({LINKEDIN})",
            f"[{('Articles', 'Artigos')[n]}](https://dev.to/sophie-pyxis)",
        ]
    )
    return f"{divider()}\n\n## {title}\n\n<table><tr>\n" + "\n".join(cells) + f"\n</tr></table>\n\n{links}"


def gallery(root: Path, n: int) -> str:
    """The projects of the profile, two in a row, each with its own picture."""
    cells = []
    wide = "sopa-architecture-formation"
    # The picture of the course is wider than the others, so it gets the last row alone.
    for repo, about in sorted(PROJECTS.items(), key=lambda item: item[0] == wide):
        picture, words = hero(root, repo, n)
        look, read = (("Open the page", "Code"), ("Abrir a página", "Código"))[n]
        cells.append(
            f'<td {'colspan="2"' if repo == wide else 'width="50%"'} valign="top">\n<a href="{page(repo, n)}"><img src="{picture}" width="100%" alt="{words}"></a>\n<h3>{about["name"][n]}</h3>\n{about["text"][n]}<br><br>\n<b><a href="{page(repo, n)}">{look}</a></b> · <a href="{code(repo, n)}">{read}</a>\n</td>'
        )
    rows = ["<tr>\n" + "\n".join(cells[i : i + 2]) + "\n</tr>" for i in range(0, len(cells), 2)]
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def main(root: Path) -> None:
    for repo in PROJECTS:
        for n, name in enumerate(FILES):
            file = root / repo / name
            text = file.read_text(encoding="utf-8")
            # The buttons come after the title and its first sentence, or right after the title when a note follows.
            head = text.index("\n# ")
            after = head + 1 + text[head + 1 :].index("\n\n") + 2
            start, rest = text[:after], text[after:]
            if "<!-- portfolio:top -->" in text:
                text = block(text, "top", top(repo, n), "")
            elif rest.startswith((">", "#")):
                text = start + block(rest, "top", top(repo, n), r"\A")
            else:
                cut = rest.index("\n\n") + 2
                text = start + rest[:cut] + block(rest[cut:], "top", top(repo, n), r"\A")
            text = block(text, "bottom", bottom(root, repo, n), r"^## (Licen[cç]|Author and rights|Autoria e direitos)")
            file.write_text(repaint(text), encoding="utf-8")
    for n, name in enumerate(FILES):
        file = root / "sophie-pyxis" / name
        text = file.read_text(encoding="utf-8")
        if "<!-- portfolio:gallery -->" not in text:
            start = text.index("### [SOPA Ontology Graph]")
            end = text.index("\n---\n", start)
            text = f"{text[:start]}{{gallery}}\n{text[end:]}"
            text = text.replace("{gallery}", "<!-- portfolio:gallery -->\n<!-- /portfolio:gallery -->")
        # A line with a rhombus takes the place of each plain rule.
        text = re.sub(r"^---$", lambda _: divider(), repaint(text), flags=re.M)
        file.write_text(block(text, "gallery", gallery(root, n), ""), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
