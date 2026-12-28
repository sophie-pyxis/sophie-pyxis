"""One standard for the READMEs of every repository: the same buttons at the top, the same way out at the bottom.

    python tools/standard.py <folder that holds all the clones>

Texts, topics and links live in projects.json. Running it twice changes nothing.
"""

import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
PROJECTS = json.loads((HERE / "projects.json").read_text(encoding="utf-8"))
OWNER = "https://github.com/sophie-pyxis"
SITE = "https://sophie-pyxis.github.io"
RAW = "https://raw.githubusercontent.com/sophie-pyxis"
LINKEDIN = "https://www.linkedin.com/in/sophie-pyxis/"
FILES = ("README.md", "README.pt-BR.md")
DARK = "14181b"


def badge(label: str, link: str, colour: str, logo: str = "", image: str = "") -> str:
    drawn = image or f"https://img.shields.io/badge/{quote(label.replace('-', '--'))}-{DARK}?style=for-the-badge" + (
        f"&logo={logo}&logoColor={colour}" if logo else ""
    )
    return f"[![{label}]({drawn})]({link})"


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
        badge(first, page(repo, n), "b8f5d0", "html5"),
        badge(other, page(repo, 1 - n), "8fd3ff", "googletranslate"),
    ]
    if PROJECTS[repo]["badge"] == "tests":
        label = ("tests", "testes")[n]
        image = f"https://img.shields.io/github/actions/workflow/status/sophie-pyxis/{repo}/ci.yml?branch=main&style=for-the-badge&label={label}&labelColor={DARK}"
        row.append(badge(label.capitalize(), f"{OWNER}/{repo}/actions/workflows/ci.yml", "", image=image))
    else:
        label = ("version", "versão")[n]
        image = f"https://img.shields.io/github/v/release/sophie-pyxis/{repo}?style=for-the-badge&label={quote(label)}&labelColor={DARK}&color=2f6b4c"
        row.append(badge(label.capitalize(), f"{OWNER}/{repo}/releases", "", image=image))
    row.append(badge(("Free to study", "Livre para estudar")[n] if course else ("MIT licence", "Licença MIT")[n], "LICENSE", ""))
    return "\n".join(row)


def bottom(root: Path, repo: str, n: int) -> str:
    cells = []
    for near in PROJECTS[repo]["near"] if repo else ("sopa-ontology-graph", "adr_hub", "case-ml-scoring-api"):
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
    return f"## {title}\n\n<table><tr>\n" + "\n".join(cells) + f"\n</tr></table>\n\n{links}"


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
            file.write_text(text, encoding="utf-8")
    for n, name in enumerate(FILES):
        file = root / "sophie-pyxis.github.io" / name
        text = block(file.read_text(encoding="utf-8"), "bottom", bottom(root, "", n), r"^## (Rights|Direitos)")
        file.write_text(text, encoding="utf-8")
        file = root / "sophie-pyxis" / name
        text = file.read_text(encoding="utf-8")
        if "<!-- portfolio:gallery -->" not in text:
            start = text.index("### [SOPA Ontology Graph]")
            end = text.index("\n---\n", start)
            text = f"{text[:start]}{{gallery}}\n{text[end:]}"
            text = text.replace("{gallery}", "<!-- portfolio:gallery -->\n<!-- /portfolio:gallery -->")
        file.write_text(block(text, "gallery", gallery(root, n), ""), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
